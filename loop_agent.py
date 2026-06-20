def fake_tool(question):

    if "date" in question:
        return "Nous sommes en 2026."

    if "python" in question:
        return "Python est un langage de programmation."

    return "Je n'ai pas trouvé."


def agent(question):

    finished = False

    while not finished:

        print("\n🤔 THINK")

        if "date" in question or "python" in question:
            action = "use_tool"
        else:
            action = "answer"


        print("🛠 ACT")
        print(action)


        if action == "use_tool":

            observation = fake_tool(question)

            print("\n👀 OBSERVE")
            print(observation)


            print("\n🤔 THINK")
            print("J'ai maintenant assez d'informations.")

            finished = True


        else:

            observation = "Pas besoin d'outil."
            finished = True


    print("\n💡 ANSWER")
    return "Réponse finale basée sur mon analyse."


response = agent(
    "Explique-moi Python"
)


print(response)