
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.dao.queue_flow_dao import QueueFlowDAO


def test_database_crud():
    dao = QueueFlowDAO()

    # Insert a test customer
    customer_id = dao.add_customer(
        "QueueFlow Test",
        "queueflow.test@example.com",
        "9000000000"
    )
    print("Customer inserted:", customer_id)

    # Read inserted customer
    customer = dao.get_customer(customer_id)
    assert customer is not None
    print("Customer read: PASSED")

    # Insert a test skill
    skill_id = dao.add_skill(
        "Temporary Test Skill",
        "Temporary CRUD testing"
    )
    print("Skill inserted:", skill_id)

    # Update customer-independent agent status
    original_agent = dao.get_agent(1)
    original_status = original_agent.availability_status

    dao.update_agent_status(1, "Busy")
    updated_agent = dao.get_agent(1)

    assert updated_agent.availability_status == "Busy"
    print("Agent update: PASSED")

    # Restore original agent status
    dao.update_agent_status(1, original_status)

    print("\nDATABASE CRUD TEST PASSED")


if __name__ == "__main__":
    test_database_crud()
