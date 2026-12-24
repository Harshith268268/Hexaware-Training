
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.dao.database_queue_flow_service import DatabaseQueueFlowService
from src.dao.queue_flow_dao import QueueFlowDAO


def test_database_workflow():
    dao = QueueFlowDAO()
    service = DatabaseQueueFlowService()

    customer_id = 1

    # Find an available agent with an assigned skill.
    agents = dao.get_all_agents()
    mappings = dao.get_all_agent_skills()

    selected = None

    for agent in agents:
        if agent[3] != "Available":
            continue

        for mapping in mappings:
            if mapping[0] == agent[0]:
                selected = (agent[0], mapping[1])
                break

        if selected:
            break

    assert selected is not None, "No available agent with a skill mapping"

    agent_id, skill_id = selected

    # Submit request to SQL Server.
    request_id = service.SubmitRequest(
        customer_id,
        skill_id,
        "High",
        "Integration Test"
    )

    print("Request submitted:", request_id)

    request = dao.get_request(request_id)
    assert request is not None
    assert request[5] == "Pending"
    print("Database request submission: PASSED")

    # Assign the request to the selected agent.
    decision_id = service.AssignAgent(request_id, agent_id)

    request = dao.get_request(request_id)
    agent = dao.get_agent(agent_id)
    decisions = dao.get_routing_decisions(request_id)

    assert request[5] == "Assigned"
    assert agent[3] == "Busy"
    assert any(row[0] == decision_id for row in decisions)

    print("Database agent assignment: PASSED")

    # Complete the request.
    result = service.CompleteRequest(request_id)

    request = dao.get_request(request_id)
    agent = dao.get_agent(agent_id)
    decisions = dao.get_routing_decisions(request_id)

    assert result is True
    assert request[5] == "Completed"
    assert agent[3] == "Available"
    assert any(
        row[0] == decision_id and row[3] == "Completed"
        for row in decisions
    )

    print("Database request completion: PASSED")
    print("\nEND-TO-END DATABASE WORKFLOW PASSED")

    print("\nTest record IDs:")
    print("Request ID:", request_id)
    print("Decision ID:", decision_id)


if __name__ == "__main__":
    test_database_workflow()
