import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Mic, MicOff, Volume2, VolumeX } from 'lucide-react';
import { useAppStore } from '../store/appStore';
import { voiceApi } from '../api/services';
import toast from 'react-hot-toast';

const VoiceControl = () => {
  const {
    isListening,
    isSpeaking,
    wakeWordDetected,
    setListening,
    setSpeaking,
    setWakeWordDetected,
    addMessage,
    setLoadingResponse,
  } = useAppStore();

  const [isVoiceEnabled, setIsVoiceEnabled] = useState(false);
  const [audioContext, setAudioContext] = useState(null);
  const [mediaStream, setMediaStream] = useState(null);
  const [wsConnection, setWsConnection] = useState(null);
  const audioRef = useRef(null);

  useEffect(() => {
    // Initialize audio context
    const initAudio = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        setMediaStream(stream);
        const context = new (window.AudioContext || window.webkitAudioContext)();
        setAudioContext(context);
        setIsVoiceEnabled(true);
      } catch (error) {
        console.error('Failed to initialize audio:', error);
        toast.error('Microphone access denied');
      }
    };

    initAudio();

    return () => {
      if (mediaStream) {
        mediaStream.getTracks().forEach(track => track.stop());
      }
      if (audioContext) {
        audioContext.close();
      }
    };
  }, []);

  useEffect(() => {
    if (isVoiceEnabled && !wsConnection) {
      connectVoiceStream();
    }
  }, [isVoiceEnabled]);

  const connectVoiceStream = async () => {
    try {
      const ws = await voiceApi.streamVoice((data) => {
        handleVoiceMessage(data);
      });
      setWsConnection(ws);
    } catch (error) {
      console.error('Failed to connect voice stream:', error);
      toast.error('Voice connection failed');
    }
  };

  const handleVoiceMessage = (data) => {
    switch (data.type) {
      case 'wake_word_detected':
        setWakeWordDetected(true);
        toast.success('Wake word detected!');
        startListening();
        break;
      
      case 'transcription':
        if (data.text && data.text.trim()) {
          handleUserSpeech(data.text);
        }
        break;
      
      case 'error':
        toast.error(`Voice error: ${data.error}`);
        break;
    }
  };

  const startListening = () => {
    if (!isVoiceEnabled) return;
    
    setListening(true);
    setWakeWordDetected(false);
    
    // Start recording audio chunks
    if (mediaStream && wsConnection) {
      const recorder = new MediaRecorder(mediaStream);
      const chunks = [];
      
      recorder.ondataavailable = (event) => {
        chunks.push(event.data);
      };
      
      recorder.onstop = () => {
        const blob = new Blob(chunks, { type: 'audio/wav' });
        const reader = new FileReader();
        reader.onload = () => {
          const base64Audio = reader.result.split(',')[1];
          wsConnection.send(JSON.stringify({
            type: 'audio',
            data: base64Audio
          }));
        };
        reader.readAsDataURL(blob);
      };
      
      recorder.start(1000); // Record in 1-second chunks
      
      // Stop recording after 5 seconds
      setTimeout(() => {
        recorder.stop();
        setListening(false);
      }, 5000);
    }
  };

  const handleUserSpeech = async (text) => {
    // Add user message
    addMessage({
      id: Date.now(),
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    });

    // Get AI response
    setLoadingResponse(true);
    try {
      const response = await fetch('http://localhost:8001/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: text,
          model: 'llama3:8b',
          temperature: 0.7,
          max_tokens: 2048,
        }),
      });

      const data = await response.json();
      
      if (data.response) {
        // Add AI response
        addMessage({
          id: Date.now() + 1,
          role: 'assistant',
          content: data.response,
          timestamp: new Date().toISOString(),
        });

        // Convert to speech
        await speakText(data.response);
      }
    } catch (error) {
      console.error('Failed to get AI response:', error);
      toast.error('Failed to get AI response');
    } finally {
      setLoadingResponse(false);
    }
  };

  const speakText = async (text) => {
    try {
      setSpeaking(true);
      
      const response = await voiceApi.textToSpeech(text, {
        voice: 'default',
        speed: 1.0,
      });

      if (response.audio_data) {
        // Convert base64 to audio and play
        const audioBlob = new Blob(
          [Uint8Array.from(atob(response.audio_data), c => c.charCodeAt(0))],
          { type: 'audio/wav' }
        );
        
        const audioUrl = URL.createObjectURL(audioBlob);
        const audio = new Audio(audioUrl);
        
        audio.onended = () => {
          setSpeaking(false);
          URL.revokeObjectURL(audioUrl);
        };
        
        audio.play();
      }
    } catch (error) {
      console.error('Failed to speak text:', error);
      setSpeaking(false);
    }
  };

  const toggleVoice = () => {
    if (isVoiceEnabled) {
      setIsVoiceEnabled(false);
      if (mediaStream) {
        mediaStream.getTracks().forEach(track => track.stop());
      }
      if (wsConnection) {
        wsConnection.close();
        setWsConnection(null);
      }
      setListening(false);
      setSpeaking(false);
      setWakeWordDetected(false);
    } else {
      // Re-enable voice
      navigator.mediaDevices.getUserMedia({ audio: true })
        .then(stream => {
          setMediaStream(stream);
          setIsVoiceEnabled(true);
          connectVoiceStream();
        })
        .catch(error => {
          console.error('Failed to enable voice:', error);
          toast.error('Failed to enable voice');
        });
    }
  };

  return (
    <div className="fixed bottom-6 right-6 z-50">
      <AnimatePresence>
        {isVoiceEnabled && (
          <motion.div
            initial={{ scale: 0, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0, opacity: 0 }}
            className="mb-4"
          >
            {/* Voice Radar */}
            <div className="relative">
              <div className={`voice-radar ${isListening ? 'animate-radar' : ''}`}>
                <div className="absolute inset-0 rounded-full bg-jarvis-400/20 animate-ping"></div>
                <div className="absolute inset-2 rounded-full bg-jarvis-400/40 animate-ping" style={{ animationDelay: '0.5s' }}></div>
                <div className="absolute inset-4 rounded-full bg-jarvis-400/60 animate-ping" style={{ animationDelay: '1s' }}></div>
              </div>
              
              {/* Status Text */}
              <div className="absolute -bottom-8 left-1/2 transform -translate-x-1/2 whitespace-nowrap">
                <span className="text-xs text-slate-400">
                  {wakeWordDetected ? 'Listening...' : 'Say "Jarvis"'}
                </span>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Voice Toggle Button */}
      <motion.button
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.9 }}
        onClick={toggleVoice}
        className={`p-4 rounded-full shadow-lg transition-all duration-300 ${
          isVoiceEnabled
            ? 'bg-jarvis-600 hover:bg-jarvis-500 shadow-neon-blue'
            : 'bg-slate-700 hover:bg-slate-600'
        }`}
      >
        <AnimatePresence mode="wait">
          {isVoiceEnabled ? (
            <motion.div
              key="enabled"
              initial={{ rotate: -90, opacity: 0 }}
              animate={{ rotate: 0, opacity: 1 }}
              exit={{ rotate: 90, opacity: 0 }}
            >
              {isSpeaking ? (
                <VolumeX className="w-6 h-6 text-white" />
              ) : (
                <Mic className="w-6 h-6 text-white" />
              )}
            </motion.div>
          ) : (
            <motion.div
              key="disabled"
              initial={{ rotate: 90, opacity: 0 }}
              animate={{ rotate: 0, opacity: 1 }}
              exit={{ rotate: -90, opacity: 0 }}
            >
              <MicOff className="w-6 h-6 text-slate-300" />
            </motion.div>
          )}
        </AnimatePresence>
      </motion.button>

      {/* Audio element for playback */}
      <audio ref={audioRef} style={{ display: 'none' }} />
    </div>
  );
};

export default VoiceControl;
