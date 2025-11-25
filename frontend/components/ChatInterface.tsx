'use client';

import { useState, useRef, useEffect } from 'react';
import { chatAPI, ChatResponse } from '@/lib/api';

interface Message {
  id: string;
  text: string;
  sender: 'user' | 'bot';
  confidence?: number;
  timestamp: Date;
}

type Language = 'en' | 'ms' | 'zh';

const translations = {
  en: {
    title: 'Uniqguru Assistant',
    status: '● Online - Powered by Uniqguru AI',
    welcome: "Hello! 👋 I'm the Uniqguru AI assistant. How can I help you today?",
    placeholder: 'Type your message...',
    send: 'Send',
    error: 'Sorry, I encountered an error. Please try again.',
    selectLanguage: 'Language',
  },
  ms: {
    title: 'Pembantu Uniqguru',
    status: '● Dalam Talian - Dikuasakan oleh Uniqguru AI',
    welcome: "Helo! 👋 Saya pembantu AI Uniqguru. Bagaimana saya boleh membantu anda hari ini?",
    placeholder: 'Taip mesej anda...',
    send: 'Hantar',
    error: 'Maaf, saya mengalami ralat. Sila cuba lagi.',
    selectLanguage: 'Bahasa',
  },
  zh: {
    title: 'Uniqguru助手',
    status: '● 在线 - 由Uniqguru AI提供支持',
    welcome: "您好！👋 我是Uniqguru的AI助手。今天我能帮您什么？",
    placeholder: '输入您的消息...',
    send: '发送',
    error: '抱歉，我遇到了错误。请重试。',
    selectLanguage: '语言',
  },
};

const languageNames = {
  en: 'English',
  ms: 'Bahasa Melayu',
  zh: '中文',
};

export default function ChatInterface() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [language, setLanguage] = useState<Language>('en');
  const [sessionId] = useState(() => `session_${Date.now()}`);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Welcome message - update when language changes
    setMessages([
      {
        id: '1',
        text: translations[language].welcome,
        sender: 'bot',
        timestamp: new Date(),
      },
    ]);
  }, [language]);

  const sendMessage = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!input.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      text: input,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response: ChatResponse = await chatAPI.sendMessage({
        message: input,
        session_id: sessionId,
        language: language,
      });

      const botMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: response.response,
        sender: 'bot',
        confidence: response.confidence,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      console.error('Error:', error);

      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: translations[language].error,
        sender: 'bot',
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-screen max-w-4xl mx-auto bg-gradient-to-br from-red-50 to-orange-50">
      {/* Header */}
      <div className="bg-gradient-to-r from-red-600 to-red-500 text-white p-6 shadow-lg">
        <div className="flex items-center space-x-4">
          <div className="bg-white rounded-lg px-3 py-2 flex items-center justify-center">
            <img
              src="/uniqguru-logo.png"
              alt="Uniqguru Logo"
              className="h-10 w-auto"
            />
          </div>
          <div>
            <h1 className="text-2xl font-bold">{translations[language].title}</h1>
            <p className="text-sm text-red-100">{translations[language].status}</p>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-xs md:max-w-md lg:max-w-lg px-6 py-3 rounded-2xl shadow-md ${
                message.sender === 'user'
                  ? 'bg-red-500 text-white rounded-br-none'
                  : 'bg-white text-gray-800 rounded-bl-none border border-gray-200'
              }`}
            >
              <p className="text-sm md:text-base whitespace-pre-wrap">{message.text}</p>
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-white px-6 py-3 rounded-2xl shadow-md border border-gray-200">
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce delay-100"></div>
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce delay-200"></div>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="p-6 bg-white border-t border-gray-200 shadow-lg">
        {/* Language Selector */}
        <div className="mb-4 flex items-center space-x-3">
          <label htmlFor="language-select" className="text-sm font-medium text-gray-700">
            {translations[language].selectLanguage}:
          </label>
          <select
            id="language-select"
            value={language}
            onChange={(e) => setLanguage(e.target.value as Language)}
            className="px-4 py-2 border-2 border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent transition-all bg-white text-gray-700"
          >
            <option value="en">{languageNames.en}</option>
            <option value="ms">{languageNames.ms}</option>
            <option value="zh">{languageNames.zh}</option>
          </select>
        </div>

        {/* Message Input */}
        <form onSubmit={sendMessage}>
          <div className="flex space-x-3">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={translations[language].placeholder}
              className="flex-1 px-6 py-4 border-2 border-gray-300 rounded-full focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent transition-all"
              disabled={isLoading}
            />
            <button
              type="submit"
              disabled={isLoading || !input.trim()}
              className="bg-red-500 text-white px-8 py-4 rounded-full hover:bg-red-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors font-semibold shadow-md"
            >
              {translations[language].send}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
