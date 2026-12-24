
from datetime import datetime

from entity.agent_skill import AgentSkill
from dao.iqueue_flow_service import IQueueFlowService
from entity.request import Request
from entity.routing_decision import RoutingDecision
from exception.agent_not_found_exception import AgentNotFoundException
from exception.no_agents_available_exception import NoAgentsAvailableException


class QueueFlowServiceImpl(IQueueFlowService):

    def __init__(self):
        self.agents = []
        self.requests = []
        self.skills = []
        self.agent_skills = []
        self.routing_decisions = []

        self.escalation_reasons = {}
        self.request_channels = {}
        self.paused_agents = set()

        self.next_request_id = 1
        self.next_decision_id = 1

    # ---------------- AGENT MANAGEMENT ----------------

    def RegisterAgent(self, agent, skillIds):
        if any(a.agent_id == agent.agent_id for a in self.agents):
            raise ValueError("Agent is already registered")

        for skill_id in skillIds:
            if not any(s.skill_id == skill_id for s in self.skills):
                raise ValueError(f"Skill {skill_id} does not exist")

        self.agents.append(agent)

        for skill_id in skillIds:
            self.agent_skills.append(
                AgentSkill(
                    agent_id=agent.agent_id,
                    skill_id=skill_id
                )
            )

    def UpdateAgentAvailability(self, agentId, status):
        agent = self._get_agent(agentId)

        if status not in ("Available", "Busy", "Offline"):
            raise ValueError("Invalid agent availability status")

        agent.status = status

        if status != "Available":
            self.paused_agents.discard(agentId)

    # ---------------- REQUEST MANAGEMENT ----------------

    def SubmitRequest(self, customerId, requiredSkillId, priority, channel):
        if not any(s.skill_id == requiredSkillId for s in self.skills):
            raise ValueError("Required skill does not exist")

        request = Request(
            request_id=self.next_request_id,
            customer_id=customerId,
            skill_id=requiredSkillId,
            request_description="Support request",
            priority=priority,
            status="Pending",
            created_at=datetime.now()
        )

        self.requests.append(request)
        self.request_channels[request.request_id] = channel
        self.next_request_id += 1

        return request

    def RouteRequest(self, requestId):
        request = self._get_request(requestId)

        if request.status != "Pending":
            raise ValueError("Only pending requests can be routed")

        matching_agents = []

        for mapping in self.agent_skills:
            if mapping.skill_id != request.skill_id:
                continue

            agent = next(
                (
                    a for a in self.agents
                    if a.agent_id == mapping.agent_id
                ),
                None
            )

            if (
                agent is not None
                and agent.status == "Available"
                and agent.agent_id not in self.paused_agents
            ):
                matching_agents.append(agent)

        if not matching_agents:
            raise NoAgentsAvailableException(
                "No available agent found for the required skill"
            )

        selected_agent = matching_agents[0]

        self.AssignAgent(requestId, selected_agent.agent_id)

        return selected_agent

    def AssignAgent(self, requestId, agentId):
        request = self._get_request(requestId)
        agent = self._get_agent(agentId)

        if request.status != "Pending":
            raise ValueError("Only pending requests can be assigned")

        if agent.status != "Available" or agentId in self.paused_agents:
            raise ValueError("Agent is not available")

        has_skill = any(
            mapping.agent_id == agentId
            and mapping.skill_id == request.skill_id
            for mapping in self.agent_skills
        )

        if not has_skill:
            raise ValueError("Agent does not have the required skill")

        request.status = "Assigned"
        agent.status = "Busy"

        decision = RoutingDecision(
            decision_id=self.next_decision_id,
            request_id=requestId,
            agent_id=agentId,
            decision_status="Assigned",
            decision_time=datetime.now()
        )

        self.routing_decisions.append(decision)
        self.next_decision_id += 1

        return decision

    def CompleteRequest(self, requestId):
        request = self._get_request(requestId)

        if request.status != "Assigned":
            raise ValueError("Only assigned requests can be completed")

        request.status = "Completed"

        for decision in self.routing_decisions:
            if (
                decision.request_id == requestId
                and decision.decision_status == "Assigned"
            ):
                decision.decision_status = "Completed"

                agent = self._get_agent(decision.agent_id)
                agent.status = "Available"

        return request

    def EscalateRequest(self, requestId, reason):
        request = self._get_request(requestId)

        if request.status not in ("Pending", "Assigned"):
            raise ValueError("Request cannot be escalated")

        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Escalation reason is required")

        self.escalation_reasons[requestId] = reason.strip()

        return request

    def PauseAgent(self, agentId, reason):
        self._get_agent(agentId)

        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Pause reason is required")

        self.paused_agents.add(agentId)

    # ---------------- ANALYTICS ----------------

    def GetAgentsByStatus(self, status):
        return [
            agent for agent in self.agents
            if agent.status == status
        ]

    def GetQueueDepthBySkill(self, skill_name):
        skill_ids = {
            skill.skill_id
            for skill in self.skills
            if skill.skill_name == skill_name
        }

        return sum(
            1 for request in self.requests
            if request.status == "Pending"
            and request.skill_id in skill_ids
        )

    def GetSlaBreachingRequests(self, sla_seconds):
        if sla_seconds < 0:
            raise ValueError("SLA seconds cannot be negative")

        now = datetime.now()
        breached_requests = []

        for request in self.requests:
            if request.status != "Pending":
                continue

            if request.created_at is None:
                continue

            wait_seconds = (
                now - request.created_at
            ).total_seconds()

            if wait_seconds > sla_seconds:
                breached_requests.append(request)

        return breached_requests

    def GetWorstWaitSkills(self):
        wait_times = {}
        now = datetime.now()

        for request in self.requests:
            if request.status != "Pending":
                continue

            if request.created_at is None:
                continue

            skill = next(
                (
                    skill for skill in self.skills
                    if skill.skill_id == request.skill_id
                ),
                None
            )

            if skill is None:
                continue

            wait_seconds = (
                now - request.created_at
            ).total_seconds()

            wait_times.setdefault(skill.skill_name, []).append(
                wait_seconds
            )

        return sorted(
            [
                (skill_name, sum(times) / len(times))
                for skill_name, times in wait_times.items()
            ],
            key=lambda item: item[1],
            reverse=True
        )

    # ---------------- HELPER METHODS ----------------

    def _get_agent(self, agentId):
        for agent in self.agents:
            if agent.agent_id == agentId:
                return agent

        raise AgentNotFoundException(
            f"Agent {agentId} not found"
        )

    def _get_request(self, requestId):
        for request in self.requests:
            if request.request_id == requestId:
                return request

        raise ValueError(f"Request {requestId} not found")
