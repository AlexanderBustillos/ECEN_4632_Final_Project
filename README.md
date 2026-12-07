# ECEN_4632_Final_Project
Introduction to digital signal processing final project. The goal is to create a robot using a Raspberry PI that can use voice recognition combined with a self hosted LLM to interact with people.

# Title: ChatBot Takeover using a Raspberry PI !
Authors: Nicholas Toutges, Alexander Bustillos
Adress: https://github.com/AlexanderBustillos/ECEN_4632_Final_Project

# Introduction
People use large language models every day to interact with their lives, work, and personal projects. To further the parasocial relationship, the goal in this project is to create a robot that you are 
able to speak with directly. Interacting with this robot would work similarly to talking with an actual living person, allowing you to create a deeper relationship with a LLM.
Ollama is the open source LLM that the project uses to interface with the world. Ollama lets you download, run, and manage LLM's allowing you to self host the model directly onto your computer.
For this project Ollama will run entirely  on a Raspberry Pi 5 using Python to store information, prompt the chatbot, and find out who is speaking. The Raspberry PI will also talk to a phone using web sockets to take in information from a phones microphone, and output information through a phones screen and speaker. The main challenges in this project will be using DSP to create a function that is able to detect/differentiate between different voices. 


Include references to papers, books, websites, or other resources that support your work.

# Methodology
Explain in detail how you approached and solved the problem.

The process begins with speaking into the mircophone of the phone, the audio file travels from a web socket to the Raspberry PI where it splits into two processes. The first process is speech to text (STT) that will turn the audio words into text and place it into a new chat message. The second process is pitch detection that will find out who is speaking currently and makes a profile and a profile ID. The user ID will be matched into the persons previous conversation. Both paths feed into the system prompt, where it will take the chat history and the new message turning it into one prompt so the model is able to find out who it is talking to. Once the prompt is ready the state node switches from idle to processing and sends the prompt to the LLM Llama. Llama will will generate the answer into a stream with chunks of information, as the chunks are coming out the state of the process is changed to talking, once the process is finished a 'Fin' signal is sent the notify that the response is done. While this process is happening the text is fed into a text accumulator that takes the text and transform them into usable words so the speech of Llama can begin before the response is done. The words are fed into the text to speech (TTS) that turns the words into audio, then there will be some post processing, as well as a signal to the state machine to signal it to go back to idle. The output of the process is then sent back out to the web socket where the phone will play the audio message generated and the phone screen will change to show a face.
The connections for this project will be a Raspberry pi connected to a power supply. If there was more time or the project was developed further the plan would be to create a fully independant system. The Raspberry PI would have USB connections to a micro phone and speaker aswell as an ESP32 connected to a OLED screen and the PI.  

Provide sufficient instructions for someone else to reproduce your implementation.

# Results

Present and discuss your results, including relevant figures, plots, or experimental data.

Highlight what worked well and what did not work as expected.

Discuss mistakes, challenges, and limitations so others can learn from your experience.

Compare your results with those reported in the literature, when possible.

# Conclusion

Did your solution work as expected?

Evaluate the quality and effectiveness of your project.

Discuss what is missing and what could be improved.

Explain what you would do differently if you continued working on the project.

# References

Include all references cited in your report.







