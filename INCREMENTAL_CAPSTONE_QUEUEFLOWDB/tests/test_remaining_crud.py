
import os
import sys
import uuid

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.dao.queue_flow_dao import QueueFlowDAO


def test_remaining_crud():
    dao = QueueFlowDAO()

    customer_id = 1
    agent_id = 1

    # Generate a unique skill name to avoid duplicate records.
    skill_name = f"Sprint4_Test_{uuid.uuid4().hex[:8]}"

    skill_id = None
    request_id = None
    decision_id = None

    try:
        # 1. SKILL INSERT AND READ
        skill_id = dao.add_skill(
            skill_name,
            "Temporary skill for Sprint 4 CRUD testing"
        )

        skill = dao.get_skill(skill_id)

        assert skill is not None
        print("Skill insert and read: PASSED")

        # 2. AGENT SKILL INSERT AND READ
        affected = dao.assign_skill(
            agent_id,
            skill_id,
            "Expert"
        )

        assert affected == 1

        agent_skills = dao.get_agent_skills(agent_id)

        assert any(row[0] == skill_id for row in agent_skills)
        print("AgentSkill insert and read: PASSED")

        # 3. REQUEST INSERT AND READ
        request_id = dao.add_request(
            customer_id,
            skill_id,
            "Temporary request for Sprint 4 CRUD testing",
            "High"
        )

        request = dao.get_request(request_id)

        assert request is not None
        print("Request insert and read: PASSED")

        # 4. REQUEST UPDATE
        affected = dao.update_request_status(
            request_id,
            "Assigned"
        )

        assert affected == 1

        updated_request = dao.get_request(request_id)

        assert updated_request[5] == "Assigned"
        print("Request update: PASSED")

        # 5. ROUTING DECISION INSERT AND READ
        decision_id = dao.add_routing_decision(
            request_id,
            agent_id,
            "Assigned"
        )

        decisions = dao.get_routing_decisions(request_id)

        assert any(row[0] == decision_id for row in decisions)
        print("RoutingDecision insert and read: PASSED")

        # 6. ROUTING DECISION UPDATE
        affected = dao.update_routing_status(
            decision_id,
            "Completed"
        )

        assert affected == 1

        updated_decisions = dao.get_routing_decisions(request_id)

        updated_decision = next(
            row for row in updated_decisions
            if row[0] == decision_id
        )

        assert updated_decision[3] == "Completed"
        print("RoutingDecision update: PASSED")

        print("\nALL REMAINING CRUD TESTS PASSED")

        print("\nTemporary record IDs:")
        print("Skill ID:", skill_id)
        print("Request ID:", request_id)
        print("Decision ID:", decision_id)

    except Exception:
        print("\nCRUD TEST FAILED")
        print("Temporary record IDs (for cleanup):")
        print("Skill ID:", skill_id)
        print("Request ID:", request_id)
        print("Decision ID:", decision_id)
        raise


if __name__ == "__main__":
    test_remaining_crud()
