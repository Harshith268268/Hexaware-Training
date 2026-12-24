
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.dao.queue_flow_dao import QueueFlowDAO


def test_database_reads():
    dao = QueueFlowDAO()

    customer = dao.get_customer(1)
    agent = dao.get_agent(1)
    skill = dao.get_skill(1)
    request = dao.get_request(1)

    assert customer is not None, "Customer not found"
    assert agent is not None, "Agent not found"
    assert skill is not None, "Skill not found"
    assert request is not None, "Request not found"

    print("Customer read: PASSED")
    print("Agent read: PASSED")
    print("Skill read: PASSED")
    print("Request read: PASSED")
    print("\nDATABASE READ TEST PASSED")


if __name__ == "__main__":
    test_database_reads()
