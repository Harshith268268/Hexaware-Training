
from src.dao.queue_flow_dao import QueueFlowDAO


class DatabaseQueueFlowService:

    def __init__(self):
        self.dao = QueueFlowDAO()

    def SubmitRequest(self, customerId, requiredSkillId, priority, channel):
        customer = self.dao.get_customer(customerId)
        skill = self.dao.get_skill(requiredSkillId)

        if customer is None:
            raise ValueError(f"Customer {customerId} does not exist")

        if skill is None:
            raise ValueError(f"Skill {requiredSkillId} does not exist")

        if priority not in ("Low", "Medium", "High"):
            raise ValueError("Invalid request priority")

        return self.dao.add_request(
            customerId,
            requiredSkillId,
            f"Support request - Channel: {channel}",
            priority
        )

    def AssignAgent(self, requestId, agentId):
        request = self.dao.get_request(requestId)
        agent = self.dao.get_agent(agentId)

        if request is None:
            raise ValueError(f"Request {requestId} does not exist")

        if agent is None:
            raise ValueError(f"Agent {agentId} does not exist")

        if request[5] != "Pending":
            raise ValueError("Only pending requests can be assigned")

        if agent[3] != "Available":
            raise ValueError("Agent is not available")

        agentSkills = self.dao.get_agent_skills(agentId)

        if not any(skill[0] == request[2] for skill in agentSkills):
            raise ValueError("Agent does not have the required skill")

        decisionId = None

        try:
            self.dao.update_agent_status(agentId, "Busy")

            self.dao.update_request_status(requestId, "Assigned")

            decisionId = self.dao.add_routing_decision(
                requestId,
                agentId,
                "Assigned"
            )

            return decisionId

        except Exception:
            # Best-effort restoration if a later database operation fails.
            self.dao.update_request_status(requestId, "Pending")
            self.dao.update_agent_status(agentId, "Available")
            raise

    def CompleteRequest(self, requestId):
        request = self.dao.get_request(requestId)

        if request is None:
            raise ValueError(f"Request {requestId} does not exist")

        if request[5] != "Assigned":
            raise ValueError("Only assigned requests can be completed")

        decisions = self.dao.get_routing_decisions(requestId)

        assignedDecision = next(
            (decision for decision in decisions
             if decision[3] == "Assigned"),
            None
        )

        if assignedDecision is None:
            raise ValueError("No assigned routing decision found")

        self.dao.update_routing_status(
            assignedDecision[0],
            "Completed"
        )

        self.dao.update_request_status(requestId, "Completed")

        self.dao.update_agent_status(
            assignedDecision[2],
            "Available"
        )

        return True
