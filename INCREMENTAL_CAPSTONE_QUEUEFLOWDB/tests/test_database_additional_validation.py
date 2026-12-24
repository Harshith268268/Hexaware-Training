
import os
import sys
import uuid

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.dao.queue_flow_dao import QueueFlowDAO
from src.dao.database_queue_flow_service import DatabaseQueueFlowService


def test_additional_validation():
    dao = QueueFlowDAO()
    service = DatabaseQueueFlowService()

    test_requests = []
    test_decisions = []
    original_statuses = {}

    try:
        # Find an agent with an existing skill mapping.
        agents = dao.get_all_agents()
        mappings = dao.get_all_agent_skills()

        candidate = next(
            (
                (agent[0], mapping[1])
                for agent in agents
                for mapping in mappings
                if agent[0] == mapping[0]
                and agent[3] == "Available"
            ),
            None
        )

        assert candidate is not None, "No available mapped agent found"

        agent_id, skill_id = candidate
        original_statuses[agent_id] = dao.get_agent(agent_id)[3]

        # TEST 1: Reject assignment to a Busy agent.
        request_id = service.SubmitRequest(
            1, skill_id, "High", "Busy Agent Test"
        )
        test_requests.append(request_id)

        dao.update_agent_status(agent_id, "Busy")

        try:
            service.AssignAgent(request_id, agent_id)
            raise AssertionError("Busy agent assignment was accepted")
        except ValueError as error:
            assert "not available" in str(error).lower()

        assert dao.get_request(request_id)[5] == "Pending"
        assert dao.get_agent(agent_id)[3] == "Busy"
        assert len(dao.get_routing_decisions(request_id)) == 0

        print("Busy agent assignment rejection: PASSED")
        print("Database consistency after busy-agent rejection: PASSED")

        # Restore agent availability.
        dao.update_agent_status(agent_id, original_statuses[agent_id])

        # TEST 2: Reject a second assignment to an already-assigned request.
        request_id = service.SubmitRequest(
            1, skill_id, "High", "Duplicate Assignment Test"
        )
        test_requests.append(request_id)

        decision_id = service.AssignAgent(request_id, agent_id)
        test_decisions.append(decision_id)

        try:
            service.AssignAgent(request_id, agent_id)
            raise AssertionError("Already-assigned request was accepted again")
        except ValueError as error:
            assert "pending" in str(error).lower()

        request = dao.get_request(request_id)
        decisions = dao.get_routing_decisions(request_id)

        assert request[5] == "Assigned"
        assert len(decisions) == 1
        assert decisions[0][0] == decision_id

        print("Duplicate assignment rejection: PASSED")
        print("Database consistency after duplicate assignment: PASSED")

        print("\nALL ADDITIONAL VALIDATION TESTS PASSED")

    finally:
        # Restore the original status of the test agent.
        for agent_id, status in original_statuses.items():
            dao.update_agent_status(agent_id, status)

        # Delete test records in foreign-key order.
        for decision_id in test_decisions:
            dao._update(
                "DELETE FROM RoutingDecision WHERE decision_id = ?",
                (decision_id,)
            )

        for request_id in test_requests:
            dao._update(
                "DELETE FROM RoutingDecision WHERE request_id = ?",
                (request_id,)
            )
            dao._update(
                "DELETE FROM Request WHERE request_id = ?",
                (request_id,)
            )


if __name__ == "__main__":
    test_additional_validation()
