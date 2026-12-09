# ECEN_4632_Final_Project
Introduction to digital signal processing final project. The goal is to create a robot using a Raspberry PI that can use voice recognition combined with a self hosted LLM to interact with people.

# Title: Human-Facing LLLM​
Authors: Nicholas Toutges, Alexander Bustillos
Address: https://github.com/AlexanderBustillos/ECEN_4632_Final_Project

# Introduction
People use large language models every day to interact with their lives, work, and personal projects. To further the para-social relationship, the goal in this project is to create a robot that you are able to speak with directly. [2]Aside from the relationship you make with the robot, there are multiple reasons to have a self hosted LLM. Without relying on another server you can have more privacy, cost predictability, improve performance and customization. [5] Currently there are a lot of data breaches that make the information about you and the information you share with a LLM vulnerable to anyone that wants it.
Interacting with this robot would work similarly to talking with an actual living person, allowing you to create a deeper relationship with a LLM.
[1] Ollama is the open source LLM that the project uses to interface with the world. Ollama lets you download, run, and manage LLM's allowing you to self host the model directly onto your computer.
For this project Ollama will run entirely  on a Raspberry Pi 5 using Python to store information, prompt the chatbot, and find out who is speaking. The Raspberry PI will also talk to a phone using web sockets to take in information from a phones microphone, and output information through a phones screen and speaker. The main challenges in this project will be using DSP to create a function that is able to detect/differentiate between different voices.[4] When intaking speech the frequency's that we care about the most are 500-8k Hz, with non tonal languages(like english) we can focus down onto the frequency that are going to be heard like 2k-4k Hz, this will allow the project to focus on building a bandpass filter to focus in on the information that needs to be sent to the voice recognition software.

# Methodology

The process begins with speaking into the microphone of the phone, the audio file travels from a web socket to the Raspberry PI where it splits into two processes. The first process is speech to text (STT) that will turn the audio words into text and place it into a new chat message. The second process is voice recognition that will find out who is speaking currently and makes a profile and a profile ID. The user ID will be matched into the persons previous conversation. The signal will first be filtered with a band pass filter to filter out unwanted noise. Both paths feed into the system prompt, where it will take the chat history and the new message turning it into one prompt so the model is able to find out who it is talking to. Once the prompt is ready the state node switches from idle to processing and sends the prompt to the LLM Llama. 
Llama will will generate the answer into a stream with chunks of information, as the chunks are coming out the state of the process is changed to talking, once the process is finished a 'Fin' signal is sent the notify that the response is done. While this process is happening the text is fed into a text accumulator that takes the text and transform them into usable words so the speech of Llama can begin before the response is done. The words are fed into the text to speech (TTS) that turns the words into audio, then there will be some post processing, as well as a signal to the state machine to signal it to go back to idle. The output of the process is then sent back out to the web socket where the phone will play the audio message generated and the phone screen will change to show a face.
The connections for this project will be a Raspberry PI connected to a power supply. The PI sends out information through a websocket that can be streamed to any device that connects to the internet.

To implement this you will need two different pieces of hardware, a Raspberry PI 5 8 gigs or better system with a power supply and microSD card to flash to the PI. Then you will need a device with a screen, microphone, speaker, and able to connect to the PI. 

![PI](images/RPi5-8GB__16699.png)

1. Use the PI Imager to flash an OS onto the PI using the micro SD card.
Download and install Raspberry Pi Imager.

Insert the microSD card into your computer.

Open Raspberry Pi Imager and select the appropriate Raspberry Pi model and operating system.

Configure the operating system and flash it onto the microSD card.

Insert the microSD card into the Raspberry Pi and power it on.

Connect the Raspberry Pi to the same network as the computer or device that will access the web interface.

2. Download the code from the repository.
Clone the GitHub repository onto the Raspberry Pi:

git clone https://github.com/USERNAME/REPOSITORY.git

Then navigate to the project directory

3. Install all the python packages
Install the Python packages required to run the project.

pip install -r requirements.txt

4. Download the STT model
Download and configure the speech-to-text model required by the project.

Make sure the model is installed in the correct directory and that the application is configured to access it.

5. Install Ollama's latest model that is suited for the PI. For the 8 gig Raspberry PI, Llama3.1:1b is recommended.
'curl -fsSL http://ollama.com/install.sh | sh'

Run the model

ollama run llama3:latest

6. Setup the web interface
Install the required web interface dependencies and configure the frontend.

Make sure the web interface communicates with the Raspberry Pi's local Python server.

7. Start the project by opening the terminal to open the python server and web page
Open a terminal on the Raspberry Pi and navigate to the project directory.

Start the Python server using the project's server startup command.

Open a second terminal and start the web using the startup command.

8. Ensure microphone access works 
The browser will only allow microphone access on secure pages, with HTTP it will consider the web page unsecure.

In chrome open up 'chrome://flags' and enter the IP address with into the 'unsafley treat insecure origin as secure'. The IP address should look like https://(IP):5173. Set the flag to enable and relaunch chrome.

9. Connect to the server and run the code as well as pull up the webpage to interact with the bot
Power on the Raspberry Pi and connected to the network.

Check that the Python server and Ollama are running.

Open the web interface from a browser on a device connected to the same network.

Allow microphone access.

Interact with the chatbot by speaking to it.

# Results

The primary objective of the digital signal processing portion of this project was to create a bandpass filter capable of reducing noise in recorded speech while keeping the frequencies necessary for voice recognition. The audio was processed using the whois.py function, which filters the input signal. Tests were conducted using different frequency ranges and filter orders to evaluate the effectiveness of the filtering process.

In order to differentiate voice between people there has to be an ID attached to each person in the database, to find which person their voice belongs the program takes in the audio and pushes it into a function. The function whois.py filters the audio signal and then outputs a cleaner audio that we are able to process. In the figures bellow there are visual representations of filtering the signal of people talking.

![FilterTest1](audio_comparison1.png)

_Figure 1. This image shows test 1 of filtering a signal with 500 - 7k Hz, this test shows audio signal of people talking and different claps_

![FilterTest2](audio_comparison2.png) 

_Figure 2. This image shows test 2 of filtering a signal with 500 - 7k Hz, this test shows regular conversation_

![FilterTest3](audio_comparison3.png) 

_Figure 3. This image shows test 3 of filtering a signal with 2k to 4k Hz, this test shows regular conversation_

![FilterTest4](images/audio_comparison4.png)

_Figure 4. This image shows test 4 of filtering a signal with 2k to 4k Hz, this test shows conversation with clapping_

Shown in figures 1 and figure 4 the bandpass filter that was designed is able to block the loud noise works well and during regular conversation the filter is able to filter the signal.

The order of the filter was a big part of filtering the signal. Initially the filter order was 101 taps, this resulted in unfavorable results. Using the mean squared error (MSE) and the peak signal to noise ratio (PSNR) it can help determine the effect of the filter. [3] The MSE measures the differences between original and filtered signals, the PSNR evaluates the signal quality improvement in dB. Interpreting the numbers a lower MSE is usually less distortion and a higher PSNR means clearer sound. Shown in figures 5-7 there are test ran showing the MSE and PSNR of higher and lower order filters.

![Test 101 orders](images/Test2k4k101.png) 

_Figure 5. This image shows the terminal of the MSE and PSNR with 101 orders._

![Test 11 orders 1](images/Test5-7k11.png) 

_Figure 6. This image shows the terminal of the MSE and PSNR with 11 orders._

![Test 11 orders 2](images/test5-8k11.png)

_Figure 7. This image shows the terminal of the MSE and PSNR with 11 orders._

Looking at figure 5 the value of the MSE is 0.01-0.02 and the PSNR is 5-14 dB of quality improvement, although there is a slight improvement looking at figures 6-7 there is a significant improvement. The MSE falls to 0.002-0.004 and the PSNR goes up to 20-25 dB of improvement. The increased order did not help as much as I hoped as increasing the power of the filter did not help. From the literature [3], the filter works best when there is loud enough noise but diminishes if the noise is too load which agrees with our results.

When creating this filter the main challenge was figuring out what the filters corner frequency's should be. Casting a wide net of values from 100-8k Hz captured all of the random noise that the microphone would pick up, this made the signal very noisy and hard to work with. Looking at the figure 2 and figure 3 its easy to see that the bandpass filter going through 500-7k Hz picks up more noise while the filter going through 2k-4k picks up less noise and gives us a cleaner signal to work with. This matches with what the literature says about frequency's people talk in. [4] In non tonal languages, like english, the only things that matter are consonants, which fall higher than 500 Hz specifically 2k-4k Hz. It is important to research nuanced things that can give you an advantage when working on projects, this allowed the filter to target a specific range. 

Overall, the experiments shows that selecting an appropriate frequency range and filter coefficients was more important than making the order more complex. The 2000–4000 Hz frequency range showed a cleaner speech signal than the 500–7000 Hz range in the tested recordings. These results helped the use of frequency filtering as a stage for improving speech input to a voice recognition system.

As for the chatbot, the audio signals cleaned up audio allows the STT function to intake the audio and transform it into readable text that can be prompted to the chatbot. This proves that the filter is able to clean up the signal, when test were ran the chatbot was able to detect the names of different people speaking. 

# Conclusion

The goal of this project was to develop system using a Raspberry Pi, digital signal processing, voice recognition, and a locally hosted large language model. The project explored how audio filtering could improve speech input while integrating speech-to-text, speaker identification, text generation, and text-to-speech into a pipeline. Although the original goal of creating a fully self-contained physical robot was not completely achieved, the project demonstrated the feasibility of combining these technologies through a Raspberry Pi and a web-based interface.
The results showed that the audio filtering process was able to reduce unwanted noise and produce a cleaner signal for speech processing. By comparing different frequency ranges, the 2000–4000 Hz filter was found to provide better noise reduction than the wider 500–7000 Hz filter during the tested recordings. Additionally, reducing the filter order from 101 taps to 11 taps helped in lower MSE and higher PSNR values. This showed that a simpler filter could produce better measured results than a more complex filter.

In this project the original plan was to interface the Raspberry PI using different peripherals, due to time constraints the plan was shortened by interfacing all of the outputs and inputs through a phone while all the processing was through the PI. The Raspberry PI would have a microphone and speaker connected via USB. The Raspberry PI would also have an OLED screen interfacing with an ESP32 to have a visual response when the program is listening, responding, thinking ect. This would allow the process to be free of any internet and websocket connections allowing the LLM do do all the processing, hearing, speaking all in one box. 
If this project was continued there would be a couple changes that could improve the program. Currently the program is dependent on a couple of function due to time restrains. With more time the functions and libraries can be removed and new ones can be created personalized specifically for this process. This would allow for more freedom and accuracy. For example, during the filtering of the signal, the function 'lfilter' which convolutes the signal by the given parameters. Using our own convolution would allow for more freedom but this function still allows for you to build your own filter. 
Another change that could have been implemented is giving the LLM a personality that is able to interact with people differently based on who you are, this would also let us model a 3D printed body for the PI and the peripherals to be housed, this would protect the components and give a physical object to speak to rather than just a screen. This personality would have a database of information of different people that the program can refer to when it recognizes who is speaking, once the person is detected the database would be appended to the prompt given to the LLM and would be able to understand who is speaking.
The biggest challenge was the time constraints, for the given time to work on the project there wasn't enough to complete everything that was initially thought of. 

In conclusion, the project partially achieved its original objective while showed the application of DSP in a system. The experiments showed that careful filter design can improve speech signal quality, while the integration of local speech processing and an LLM shows a grounds for a more interactive and privacy focused system. The project also highlighted the challenges of integrating multiple software components and hardware interfaces into a real-time application.

# References

[1] Ollama, “Quickstart,” Ollama Documentation. [Online]. https://docs.ollama.com/quickstart
[2] Towards Data Science, “Self Hosting Your First LLM.” [Online]. https://towardsdatascience.com/self-hosting-your-first-llm/
[3] S. Sawant, “Audio Signal Filtering Using FIR Low-Pass Filter in Python,” https://medium.com/@sudikshasawant31/audio-signal-filtering-using-fir-low-pass-filter-in-python-6024e60e2fcb
[4] DPA Microphones, “Facts About Speech Intelligibility,” Mic University. [Online]. https://www.dpamicrophones.com/mic-university/background-knowledge/facts-about-speech-intelligibility/
[5] FireTail, “AI Incident Tracker: AI Breaches and Incidents.” [Online]. https://www.firetail.ai/ai-breach-tracker

# Presentation

![Presentation](images/FinalProjectPresentation.pdf)


