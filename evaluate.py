import time
from search import load, search
from ask import answer

QUESTIONS = """What is the course code for Arduino Microcontroller Concepts?
What tools are needed to get started with Arduino coding?
What does USB do?
What kinds of USB cables are there?
How is an Arduino circuit powered?
What hardware do I need before installing the Arduino IDE?
Name some Arduino boards.
How do I create a new project?
How do I open the Blink example?
How do I select my board?
Where do I select the serial port?
How do I upload a program?
Which button checks for compilation errors?
What is an Arduino program called?
What license do the C/C++ libraries use?
What are the two main functions in a sketch?
What is the purpose of setup()?
What does loop() do?
How are Arduino pins configured by default?
What are pull-up resistors used for?
What does pinMode() do?
How much current can an output pin provide?
What does digitalWrite() do?
What does analogRead() do?
What does digitalRead() detect?
What is the capital of France?
What is third normal form?
Who invented the telephone?
How do I connect a Raspberry Pi to Kubernetes?
What is the price of an Arduino UNO today?""".splitlines()

load("notes.pdf")
with open("results.txt", "w") as out:
    for n, q in enumerate(QUESTIONS, 1):
        try:
            a = answer(q)
        except Exception as e:
            a = f"ERROR: {e}"
        pages = [c["page"] for _, c in search(q)]
        line = f"{n}. {q}\nRetrieved pages: {pages}\nAnswer: {a}\n"
        print(line)
        out.write(line + "\n")
        out.flush()
        time.sleep(7)
