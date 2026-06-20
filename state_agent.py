def agent(question):

    state = {
        "question": question,
        "steps": [],
        "observation": None,
    }

    print("\n🤔 THINK")

    state["steps"].append("analyse_question")

    if "python" in question.lower():

        print("🛠 ACT")

        state["steps"].append("use_python_tool")

        observation = "Python est un langage de programmation."

        state["observation"] = observation

        print("👀 OBSERVE")
        print(observation)

    print("\n💡 ANSWER")

    return {
        "answer": state["observation"],
        "state": state
    }


result = agent(
    "Explique Python"
)

print(result)