import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Bot, User, Copy, Trash2, Download, Settings } from 'lucide-react';
import { useAppStore } from '../store/appStore';
import { llmApi } from '../api/services';
import toast from 'react-hot-toast';
import ReactMarkdown from 'react-markdown';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';

const ChatPage = () => {
  const {
    messages,
    isLoadingResponse,
    addMessage,
    updateLastMessage,
    setLoadingResponse,
    clearMessages,
    settings,
  } = useAppStore();

  const [inputMessage, setInputMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Focus input on mount
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    
    if (!inputMessage.trim() || isLoadingResponse) return;

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: inputMessage.trim(),
      timestamp: new Date().toISOString(),
    };

    // Add user message
    addMessage(userMessage);
    setInputMessage('');
    setIsTyping(true);
    setLoadingResponse(true);

    // Add placeholder for AI response
    const aiMessageId = Date.now() + 1;
    addMessage({
      id: aiMessageId,
      role: 'assistant',
      content: '',
      timestamp: new Date().toISOString(),
    });

    try {
      // Stream the response
      await llmApi.chatStream(
        userMessage.content,
        {
          model: settings.llm.model,
          temperature: settings.llm.temperature,
          maxTokens: settings.llm.maxTokens,
        },
        (chunk) => {
          if (chunk.type === 'chunk') {
            updateLastMessage(chunk.content);
          }
        }
      );
    } catch (error) {
      console.error('Failed to get AI response:', error);
      toast.error('Failed to get AI response');
      
      // Update the message with error
      updateLastMessage('Sorry, I encountered an error while processing your request.');
    } finally {
      setIsTyping(false);
      setLoadingResponse(false);
    }
  };

  const copyMessage = async (content) => {
    try {
      await navigator.clipboard.writeText(content);
      toast.success('Message copied to clipboard');
    } catch (error) {
      toast.error('Failed to copy message');
    }
  };

  const exportChat = () => {
    const chatContent = messages
      .map(msg => `${msg.role === 'user' ? 'You' : 'Jarvis'}: ${msg.content}`)
      .join('\n\n');
    
    const blob = new Blob([chatContent], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `jarvis-chat-${new Date().toISOString().split('T')[0]}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    toast.success('Chat exported successfully');
  };

  const clearChat = () => {
    if (window.confirm('Are you sure you want to clear the chat history?')) {
      clearMessages();
      toast.success('Chat history cleared');
    }
  };

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString([], {
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const MessageComponent = ({ message }) => {
    const isUser = message.role === 'user';
    
    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}
      >
        <div className={`flex max-w-3xl ${isUser ? 'flex-row-reverse' : 'flex-row'} items-start space-x-3`}>
          {/* Avatar */}
          <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
            isUser 
              ? 'bg-jarvis-600 text-white' 
              : 'bg-gradient-to-br from-jarvis-400 to-cyan-400 text-white'
          }`}>
            {isUser ? (
              <User className="w-4 h-4" />
            ) : (
              <Bot className="w-4 h-4" />
            )}
          </div>

          {/* Message Content */}
          <div className={`flex-1 ${isUser ? 'text-right' : 'text-left'}`}>
            <div className={`inline-block p-4 rounded-lg ${
              isUser
                ? 'bg-jarvis-600 text-white'
                : 'bg-dark-800 text-slate-200 border border-slate-700'
            }`}>
              {isUser ? (
                <p className="whitespace-pre-wrap">{message.content}</p>
              ) : (
                <div className="prose prose-invert max-w-none">
                  <ReactMarkdown
                    components={{
                      code({ node, inline, className, children, ...props }) {
                        const match = /language-(\w+)/.exec(className || '');
                        return !inline && match ? (
                          <SyntaxHighlighter
                            style={tomorrow}
                            language={match[1]}
                            PreTag="div"
                            {...props}
                          >
                            {String(children).replace(/\n$/, '')}
                          </SyntaxHighlighter>
                        ) : (
                          <code className={className} {...props}>
                            {children}
                          </code>
                        );
                      },
                    }}
                  >
                    {message.content}
                  </ReactMarkdown>
                </div>
              )}
            </div>
            
            {/* Message Actions */}
            <div className={`flex items-center space-x-2 mt-2 ${isUser ? 'justify-end' : 'justify-start'}`}>
              <span className="text-xs text-slate-400">
                {formatTimestamp(message.timestamp)}
              </span>
              <button
                onClick={() => copyMessage(message.content)}
                className="p-1 hover:bg-slate-700/50 rounded transition-colors"
                title="Copy message"
              >
                <Copy className="w-3 h-3 text-slate-400" />
              </button>
            </div>
          </div>
        </div>
      </motion.div>
    );
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between p-6 border-b border-slate-700/50">
        <div>
          <h1 className="text-2xl font-bold text-gradient">AI Chat</h1>
          <p className="text-slate-400">Conversation with Jarvis AI</p>
        </div>
        
        <div className="flex items-center space-x-2">
          <button
            onClick={exportChat}
            className="jarvis-button-secondary flex items-center space-x-2"
            disabled={messages.length === 0}
          >
            <Download className="w-4 h-4" />
            <span>Export</span>
          </button>
          
          <button
            onClick={clearChat}
            className="jarvis-button-secondary flex items-center space-x-2"
            disabled={messages.length === 0}
          >
            <Trash2 className="w-4 h-4" />
            <span>Clear</span>
          </button>
          
          <button className="jarvis-button-secondary">
            <Settings className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        <AnimatePresence>
          {messages.length === 0 ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex flex-col items-center justify-center h-full text-center"
            >
              <div className="w-16 h-16 bg-gradient-to-br from-jarvis-400 to-cyan-400 rounded-full flex items-center justify-center mb-4">
                <Bot className="w-8 h-8 text-white" />
              </div>
              <h2 className="text-xl font-semibold text-slate-200 mb-2">
                Welcome to Jarvis 2.0
              </h2>
              <p className="text-slate-400 max-w-md">
                I'm your AI assistant. Ask me anything, and I'll help you with tasks, 
                answer questions, generate content, and more.
              </p>
            </motion.div>
          ) : (
            messages.map((message) => (
              <MessageComponent key={message.id} message={message} />
            ))
          )}
        </AnimatePresence>

        {/* Typing Indicator */}
        {isTyping && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex justify-start mb-4"
          >
            <div className="flex items-start space-x-3">
              <div className="w-8 h-8 bg-gradient-to-br from-jarvis-400 to-cyan-400 rounded-full flex items-center justify-center">
                <Bot className="w-4 h-4 text-white" />
              </div>
              <div className="bg-dark-800 border border-slate-700 rounded-lg p-4">
                <div className="typing-indicator">
                  <div className="typing-dot"></div>
                  <div className="typing-dot"></div>
                  <div className="typing-dot"></div>
                </div>
              </div>
            </div>
          </motion.div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="p-6 border-t border-slate-700/50">
        <form onSubmit={handleSendMessage} className="flex space-x-4">
          <div className="flex-1">
            <textarea
              ref={inputRef}
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Type your message here... (Press Enter to send, Shift+Enter for new line)"
              className="jarvis-textarea w-full h-12 resize-none"
              rows={1}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSendMessage(e);
                }
              }}
              disabled={isLoadingResponse}
            />
          </div>
          
          <button
            type="submit"
            disabled={!inputMessage.trim() || isLoadingResponse}
            className="jarvis-button px-6 h-12 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Send className="w-5 h-5" />
          </button>
        </form>
        
        <div className="mt-2 text-xs text-slate-400">
          Using {settings.llm.model} • Temperature: {settings.llm.temperature}
        </div>
      </div>
    </div>
  );
};

export default ChatPage;
