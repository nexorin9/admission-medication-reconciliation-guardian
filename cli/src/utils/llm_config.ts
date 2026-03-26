import * as dotenv from 'dotenv';
import * as path from 'path';
import * as fs from 'fs';

// Load environment variables from .env file in project root
const projectRoot = path.resolve(__dirname, '../..');
const envPath = path.join(projectRoot, '.env');

if (fs.existsSync(envPath)) {
  dotenv.config({ path: envPath });
}

export interface LLMConfig {
  llmProvider: string;
  apiKey?: string;
}

/**
 * Get LLM configuration from command options or environment variables
 */
export function loadEnvConfig(llmProvider?: string, apiKey?: string): LLMConfig {
  const provider = llmProvider || process.env.LLM_PROVIDER || 'dashscope';

  let key = apiKey;
  if (!key) {
    switch (provider.toLowerCase()) {
      case 'openai':
        key = process.env.OPENAI_API_KEY;
        break;
      case 'anthropic':
        key = process.env.ANTHROPIC_API_KEY;
        break;
      case 'dashscope':
        key = process.env.DASHSCOPE_API_KEY;
        break;
    }
  }

  return {
    llmProvider: provider.toLowerCase(),
    apiKey: key
  };
}

/**
 * Get environment variable value
 */
export function getEnvVar(name: string, defaultValue?: string): string | undefined {
  return process.env[name] || defaultValue;
}