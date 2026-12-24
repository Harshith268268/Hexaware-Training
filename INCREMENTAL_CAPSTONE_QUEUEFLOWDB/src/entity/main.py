
from entity.agent import Agent
from entity.customer import Customer
from entity.skill import Skill
from entity.agent_skill import AgentSkill
from entity.request import Request
from entity.routing_decision import RoutingDecision


def main():

    print("========== QUEUEFLOW DB - SPRINT 2 DEMO ==========")

    # 1. Create Agent
    agent = Agent(1, "Rahul", "Sharma", "Available")

    # 2. Create Customer
    customer = Customer(
        1, "Arun", "Kumar",
        "arun@gmail.com", "9876543210"
    )

    # 3. Create Skill
    skill = Skill(1, "Python", "Python technical support")

    # 4. Create AgentSkill
    agent_skill = AgentSkill(1, 1, "Expert")

    # 5. Create Request
    request = Request(
        1, 1, 1,
        "Need help with Python",
        "High",
        "Pending"
    )

    # 6. Create RoutingDecision
    decision = RoutingDecision(
        1, 1, 1, "Assigned"
    )

    print("\n--- Entity Objects ---")
    print("Agent:", agent.get_display_name())
    print("Agent Status:", agent.status)

    print("Customer:", customer.get_display_name())
    print("Customer Email:", customer.email)

    print("Skill:", skill.skill_name)
    print("Agent Skill Level:", agent_skill.proficiency_level)

    print("Request Priority:", request.priority)
    print("Request Status:", request.status)

    print("Routing Decision:", decision.decision_status)

    # 7. Demonstrate polymorphism
    print("\n--- Polymorphism Demonstration ---")

    people = [agent, customer]

    for person in people:
        print(person.get_display_name())

    # 8. Demonstrate validation
    print("\n--- Validation Demonstration ---")

    try:
        agent.status = "Unknown"
    except ValueError as error:
        print("Agent validation:", error)

    try:
        skill.skill_id = -5
    except ValueError as error:
        print("Skill validation:", error)

    try:
        request.priority = "Urgent"
    except ValueError as error:
        print("Request validation:", error)

    print("\n========== SPRINT 2 DEMO COMPLETED ==========")


if __name__ == "__main__":
    main()
