from agents import Agent, Runner, function_tool


@function_tool
def search_orders(customer_id: str) -> str:
    """Look up order details for a given customer ID."""
    return ORDERS.get(customer_id, f"No orders found for customer {customer_id}")


@function_tool
def get_customer(customer_id: str) -> str:
    """Look up customer details for a given customer ID."""
    return CUSTOMERS.get(customer_id, f"No customer found with ID {customer_id}")


def build_agent():
    """Return an Agent with both tools, structured output, and a step limit.

    Pass `model=MODEL` and `model_settings=SETTINGS` -- both are configured
    above, so you never have to pick a model or a provider.
    """
    return Agent(
        name="SupportAgent",
        instructions=(
            "You are a customer support assistant. Always use the provided tools "
            "(`search_orders` and `get_customer`) to look up customer and order details "
            "rather than guessing. If no matching record exists, set `resolved` to False."
        ),
        model=MODEL,
        model_settings=SETTINGS,
        tools=[search_orders, get_customer],
        output_type=SupportAnswer,
    )


async def answer(question):
    """Run the agent and return the SupportAnswer."""
    agent = build_agent()
    result = await Runner.run(agent, question, max_turns=5)
    return result.final_output
