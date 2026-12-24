
import os
import sys
import uuid

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.dao.queue_flow_dao import QueueFlowDAO
from src.dao.database_queue_flow_service import DatabaseQueueFlowService


def test_database_validation():
    dao = QueueFlowDAO()
    service = DatabaseQueueFlowService()

    skill_id = None
    request_id = None

    try:
        # Create a temporary skill without assigning it to any agent.
        skill_id = dao.add_skill(
            f"Validation_Test_{uuid.uuid4().hex[:8]}",
            "Temporary skill for validation testing"
        )

        request_id = service.SubmitRequest(
            1, skill_id, "High", "Validation Test"
        )

        # Test 1: Agent without the required skill.
        original_agent_status = dao.get_agent(1)[3]

        try:
            service.AssignAgent(request_id, 1)
            raise AssertionError("Invalid agent assignment was accepted")
        except ValueError as error:
            assert "required skill" in str(error).lower()
            print("Invalid skill assignment rejection: PASSED")

        # Verify no database changes occurred.
        request = dao.get_request(request_id)
        agent = dao.get_agent(1)
        decisions = dao.get_routing_decisions(request_id)

        assert request[5] == "Pending"
        assert agent[3] == original_agent_status
        assert len(decisions) == 0

        print("Database consistency after failed assignment: PASSED")

        # Test 2: Completing a pending request.
        try:
            service.CompleteRequest(request_id)
            raise AssertionError("Pending request was completed")
        except ValueError as error:
            assert "assigned" in str(error).lower()
            print("Pending request completion rejection: PASSED")

        request = dao.get_request(request_id)
        assert request[5] == "Pending"

        print("Database consistency after failed completion: PASSED")

        print("\nALL DATABASE VALIDATION TESTS PASSED")

    finally:
        if request_id is not None:
            dao._update(
                "DELETE FROM Request WHERE request_id = ?",
                (request_id,)
            )

        if skill_id is not None:
            dao._update(
                "DELETE FROM Skill WHERE skill_id = ?",
                (skill_id,)
            )


if __name__ == "__main__":
    test_database_validation()
