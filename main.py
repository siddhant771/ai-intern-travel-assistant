from agent import TravelAgent


def main():

    print("=" * 50)
    print("       AI TRAVEL ASSISTANT")
    print("=" * 50)

    print("\nHello! I can help you find hotels,")
    print("calculate booking prices, and check cancellation policies.")

    print("\nType 'exit' to end the conversation.\n")

    # Create one agent for the entire conversation
    agent = TravelAgent()

    while True:

        user_message = input("You: ").strip()

        # Handle empty input
        if not user_message:
            print("Please enter a message.\n")
            continue

        # Exit the application
        if user_message.lower() in ["exit", "quit"]:
            print("\nTravel Assistant: Goodbye!")
            break

        try:
            response = agent.send_message(user_message)

            print(f"\nTravel Assistant: {response}\n")

        except Exception as error:
            print(f"\nSomething went wrong: {error}\n")


if __name__ == "__main__":
    main()