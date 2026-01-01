import threading
import sys
import time
import pyaudio
import numpy as np 
import matplotlib.pyplot as plt 
import wave
import speech_recognition as sr 
from speech_recognition import AudioData

stop_event=threading.Event()

def wait_for_enter():
    input("Press enter to stop recording...")
    stop_event.set()

def spinner():
    spinner_chars='|/-\\'
    idx=0
    while not stop_event.is_set():
        sys.stdout.write('/rRecording...'+spinner_chars[idx%len(spinner_chars)])
        sys.stdout.flush()
        idx+=1
        time.sleep(0.1)
    sys.stdout.write('\rRecording stopped.\n')

def record_until_enter():
    p=pyaudio.PyAudio()
    format=pyaudio.paInt16
    channels=1
    rate=16000
    frames_per_buffer=1024
    stream=p.open(format=format,channels=channels,rate=rate,input=True,frames_per_buffer=frames_per_buffer)
    frames=[]
    threading.Thread(target=wait_for_enter).start()
    threading.Thread(target=spinner).start()
    while not stop_event.is_set():
        try:
            data=stream.read(frames_per_buffer)
            frames.append(data)
        except Exception as e:
            print("Error reading stream:",e)
            break
    stream.stop_stream()
    stream.close()
    sample_width=p.get_sample_size(format)
    p.terminate()

    audio_data=b''.join(frames)
    return audio_data,rate,sample_width

def save_audio(data,rate,width,filename="audio.wav"):
    with wave.open(filename,"wb") as wf:
        wf.setchannels(1)
        wf.setsampwidth(width)
        wf.setframerate(rate)
        wf.writeframes(data)
    print("saved:", filename)

def transcribe_audio(data,rate,width,filename="transcription.txt"):
    r=sr.Recognizer()
    audio=AudioData(data,rate,width)
    try:
        text=r.recognize_google(audio)
    except sr.UnknownVaulueError:
        text="Could not understand audio"
    except sr.RequestError as e:
        text=f"API Error :{e}"
    print("Transcription:", text)
    with open(filename,"w") as f:
        f.write(text)
    print("saved",filename)

def plot_waveform(date,rate):
    samples=np.frombuffer(data,dtype=np.int16)
    time_axis=np.linspace(0,len(samples)/rate,len(samples))
    plt.figure(figsize=(10,4))
    plt.plot(time_axis,samples,color="blue")
    plt.title("You voice waveform")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Amplitude")
    plt.grid(True,alpha=0.3)
    plt.tight_layout()
    plt.show()

def main():
    print("="*40)
    print("Hello AI, can you hear me?")
    print("="*40)

    print("Speak into your mic")

    audio_data,rate,width=record_until_enter()
    save_audio(audio_data,rate,width)
    transcribe_audio(audio_data,rate,width)
    plot_waveform(audio_data,rate)

if __name__=="__main__":
    main()