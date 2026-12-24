
from dao.queue_flow_service_impl import QueueFlowServiceImpl
from entity.agent import Agent
from entity.skill import Skill


def main():
    service = QueueFlowServiceImpl()

    # Add skill
    technical_skill = Skill(
        skill_id=1,
        skill_name="Technical Support",
        description="Technical assistance"
    )
    service.skills.append(technical_skill)

    # Register agent
    agent = Agent(
        agent_id=1,
        first_name="John",
        last_name="Smith"
    )
    service.RegisterAgent(agent, [1])

    # Submit request
    request = service.SubmitRequest(
        customerId=1,
        requiredSkillId=1,
        priority="High",
        channel="Web"
    )

    print("Request submitted:", request.request_id)
    print("Request status:", request.status)

    # Route request
    assigned_agent = service.RouteRequest(request.request_id)

    print("Assigned agent:", assigned_agent.get_display_name())
    print("Request status after routing:", request.status)
    print("Routing decisions:", len(service.routing_decisions))

    # Complete request
    service.CompleteRequest(request.request_id)

    print("Request status after completion:", request.status)
    print("Agent availability:", agent.status)

    print("\nSPRINT 3 CORE FLOW DEMO COMPLETED")


if __name__ == "__main__":
    main()
