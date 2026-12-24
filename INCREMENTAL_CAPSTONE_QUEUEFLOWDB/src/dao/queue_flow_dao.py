
from src.dao.database_connection import DatabaseConnection


class QueueFlowDAO:

    # ---------------- CUSTOMER ----------------

    def add_customer(self, name, email, phone):
        query = """
            INSERT INTO Customer (customer_name, email, phone)
            OUTPUT INSERTED.customer_id
            VALUES (?, ?, ?)
        """
        return self._insert(query, (name, email, phone))

    def get_customer(self, customer_id):
        return self._fetch_one(
            "SELECT * FROM Customer WHERE customer_id = ?",
            (customer_id,)
        )

    # ---------------- AGENT ----------------

    def add_agent(self, name, email, status="Available"):
        query = """
            INSERT INTO Agent (agent_name, email, availability_status)
            OUTPUT INSERTED.agent_id
            VALUES (?, ?, ?)
        """
        return self._insert(query, (name, email, status))

    def get_agent(self, agent_id):
        return self._fetch_one(
            "SELECT * FROM Agent WHERE agent_id = ?",
            (agent_id,)
        )

    def update_agent_status(self, agent_id, status):
        return self._update(
            "UPDATE Agent SET availability_status = ? WHERE agent_id = ?",
            (status, agent_id)
        )

    # ---------------- SKILL ----------------

    def add_skill(self, name, description):
        query = """
            INSERT INTO Skill (skill_name, description)
            OUTPUT INSERTED.skill_id
            VALUES (?, ?)
        """
        return self._insert(query, (name, description))

    def get_skill(self, skill_id):
        return self._fetch_one(
            "SELECT * FROM Skill WHERE skill_id = ?",
            (skill_id,)
        )

    # ---------------- AGENT SKILL ----------------

    def assign_skill(self, agent_id, skill_id, proficiency):
        query = """
            INSERT INTO AgentSkill (agent_id, skill_id, proficiency_level)
            VALUES (?, ?, ?)
        """
        return self._update(
            query, (agent_id, skill_id, proficiency)
        )

    def get_agent_skills(self, agent_id):
        return self._fetch_all(
            """
            SELECT s.skill_id, s.skill_name, a.proficiency_level
            FROM AgentSkill a
            JOIN Skill s ON a.skill_id = s.skill_id
            WHERE a.agent_id = ?
            """,
            (agent_id,)
        )

    def get_all_agents(self):
        return self._fetch_all(
            "SELECT * FROM Agent ORDER BY agent_id",
            ()
        )

    def get_all_skills(self):
        return self._fetch_all(
            "SELECT * FROM Skill ORDER BY skill_id",
            ()
        )

    def get_all_agent_skills(self):
        return self._fetch_all(
            """
            SELECT agent_id, skill_id, proficiency_level
            FROM AgentSkill
            ORDER BY agent_id, skill_id
            """,
            ()
        )


    # ---------------- REQUEST ----------------

    def add_request(self, customer_id, skill_id, description,
                    priority="Medium"):
        query = """
            INSERT INTO Request
                (customer_id, skill_id, request_description, priority)
            OUTPUT INSERTED.request_id
            VALUES (?, ?, ?, ?)
        """
        return self._insert(
            query, (customer_id, skill_id, description, priority)
        )

    def get_request(self, request_id):
        return self._fetch_one(
            "SELECT * FROM Request WHERE request_id = ?",
            (request_id,)
        )

    def update_request_status(self, request_id, status):
        return self._update(
            "UPDATE Request SET status = ? WHERE request_id = ?",
            (status, request_id)
        )

    # ---------------- ROUTING DECISION ----------------

    def add_routing_decision(self, request_id, agent_id,
                             decision_status="Assigned"):
        query = """
            INSERT INTO RoutingDecision
                (request_id, agent_id, decision_status)
            OUTPUT INSERTED.decision_id
            VALUES (?, ?, ?)
        """
        return self._insert(
            query, (request_id, agent_id, decision_status)
        )

    def get_routing_decisions(self, request_id):
        return self._fetch_all(
            """
            SELECT * FROM RoutingDecision
            WHERE request_id = ?
            ORDER BY decision_time DESC
            """,
            (request_id,)
        )

    def update_routing_status(self, decision_id, status):
        return self._update(
            """
            UPDATE RoutingDecision
            SET decision_status = ?
            WHERE decision_id = ?
            """,
            (status, decision_id)
        )

    # ---------------- TRANSACTION-SAFE OPERATIONS ----------------

    def assign_agent_transaction(self, request_id, agent_id):
        connection = DatabaseConnection.get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT status, skill_id
                FROM Request WITH (UPDLOCK, HOLDLOCK)
                WHERE request_id = ?
                """,
                (request_id,)
            )
            request = cursor.fetchone()

            if request is None:
                raise ValueError(f"Request {request_id} does not exist")

            if request[0] != "Pending":
                raise ValueError("Only pending requests can be assigned")

            required_skill_id = request[1]

            cursor.execute(
                """
                SELECT availability_status
                FROM Agent WITH (UPDLOCK, HOLDLOCK)
                WHERE agent_id = ?
                """,
                (agent_id,)
            )
            agent = cursor.fetchone()

            if agent is None:
                raise ValueError(f"Agent {agent_id} does not exist")

            if agent[0] != "Available":
                raise ValueError("Agent is not available")

            cursor.execute(
                """
                SELECT 1
                FROM AgentSkill
                WHERE agent_id = ? AND skill_id = ?
                """,
                (agent_id, required_skill_id)
            )

            if cursor.fetchone() is None:
                raise ValueError("Agent does not have the required skill")

            cursor.execute(
                """
                UPDATE Agent
                SET availability_status = 'Busy'
                WHERE agent_id = ?
                """,
                (agent_id,)
            )

            cursor.execute(
                """
                UPDATE Request
                SET status = 'Assigned'
                WHERE request_id = ?
                """,
                (request_id,)
            )

            cursor.execute(
                """
                INSERT INTO RoutingDecision
                    (request_id, agent_id, decision_status)
                OUTPUT INSERTED.decision_id
                VALUES (?, ?, 'Assigned')
                """,
                (request_id, agent_id)
            )

            decision_id = cursor.fetchone()[0]

            connection.commit()
            return decision_id

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def complete_request_transaction(self, request_id):
        connection = DatabaseConnection.get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT status
                FROM Request WITH (UPDLOCK, HOLDLOCK)
                WHERE request_id = ?
                """,
                (request_id,)
            )
            request = cursor.fetchone()

            if request is None:
                raise ValueError(f"Request {request_id} does not exist")

            if request[0] != "Assigned":
                raise ValueError("Only assigned requests can be completed")

            cursor.execute(
                """
                SELECT TOP 1 decision_id, agent_id
                FROM RoutingDecision WITH (UPDLOCK, HOLDLOCK)
                WHERE request_id = ? AND decision_status = 'Assigned'
                ORDER BY decision_time DESC
                """,
                (request_id,)
            )
            decision = cursor.fetchone()

            if decision is None:
                raise ValueError("No assigned routing decision found")

            decision_id, agent_id = decision

            cursor.execute(
                """
                UPDATE RoutingDecision
                SET decision_status = 'Completed'
                WHERE decision_id = ?
                """,
                (decision_id,)
            )

            cursor.execute(
                """
                UPDATE Request
                SET status = 'Completed'
                WHERE request_id = ?
                """,
                (request_id,)
            )

            cursor.execute(
                """
                UPDATE Agent
                SET availability_status = 'Available'
                WHERE agent_id = ?
                """,
                (agent_id,)
            )

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()


    # ---------------- COMMON DATABASE METHODS ----------------

    def _insert(self, query, values):
        connection = DatabaseConnection.get_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(query, values)
            inserted_id = cursor.fetchone()[0]
            connection.commit()
            return inserted_id

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def _fetch_one(self, query, values):
        connection = DatabaseConnection.get_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(query, values)
            return cursor.fetchone()

        finally:
            connection.close()

    def _fetch_all(self, query, values):
        connection = DatabaseConnection.get_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(query, values)
            return cursor.fetchall()

        finally:
            connection.close()

    def _update(self, query, values):
        connection = DatabaseConnection.get_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(query, values)
            affected_rows = cursor.rowcount
            connection.commit()
            return affected_rows

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
