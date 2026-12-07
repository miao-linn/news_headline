/**
 * API 配置：所有可变的值都从 .env.local 读取（见同目录下 .env.example 模板）
 * Vite 只会把 VITE_ 开头的变量注入到前端代码里
 */

// 后端 API 基础地址
export const apiConfig = {
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
}

// AI 问答配置（默认值是为了在没配 .env.local 时也不至于报错）
export const aiChatConfig = {
  apiEndpoint:
    import.meta.env.VITE_AI_API_ENDPOINT ||
    'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions',
  apiKey: import.meta.env.VITE_AI_API_KEY || '',
  model: import.meta.env.VITE_AI_MODEL || 'qwen-plus',
}