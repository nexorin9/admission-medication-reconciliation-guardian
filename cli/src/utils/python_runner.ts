import { spawn } from 'child_process';
import * as path from 'path';

/**
 * Run Python analysis script and return parsed result
 */
export function runPythonAnalysis(args: string[]): Promise<any> {
  return new Promise((resolve, reject) => {
    // Determine project root by going up from this file's location
    // cli/src/utils/python_runner.ts -> cli/src/utils -> cli/src -> project root
    const projectRoot = path.resolve(__dirname, '..', '..', '..');

    // Build python command
    const pythonCmd = process.platform === 'win32' ? 'python' : 'python3';

    // Use module syntax to ensure proper package resolution
    // This avoids path issues on different platforms
    const moduleArgs = ['-m', 'src.cli_entry', ...args];

    runPythonCommand(pythonCmd, moduleArgs, projectRoot, resolve, reject);
  });
}

function runPythonCommand(
  cmd: string,
  args: string[],
  cwd: string,
  resolve: (value: any) => void,
  reject: (reason: any) => void
): void {
  const proc = spawn(cmd, args, {
    cwd,
    shell: true,
    stdio: ['pipe', 'pipe', 'pipe']
  });

  let stdout = '';
  let stderr = '';

  proc.stdout.on('data', (data) => {
    stdout += data.toString();
  });

  proc.stderr.on('data', (data) => {
    stderr += data.toString();
  });

  proc.on('close', (code) => {
    if (code === 0) {
      try {
        // Try to parse the full stdout as JSON (handle pretty-printed JSON)
        const trimmedStdout = stdout.trim();
        try {
          resolve(JSON.parse(trimmedStdout));
        } catch {
          // If full parse fails, try to extract JSON from the output
          // Look for JSON object/brackets in the output
          const jsonMatch = trimmedStdout.match(/\{[\s\S]*\}/);
          if (jsonMatch) {
            resolve(JSON.parse(jsonMatch[0]));
          } else {
            // If no JSON found, return raw output
            resolve({ output: trimmedStdout, raw: true });
          }
        }
      } catch (error: any) {
        reject(new Error(`解析Python输出失败: ${error?.message}`));
      }
    } else {
      reject(new Error(stderr || `Python进程退出码: ${code}`));
    }
  });

  proc.on('error', (error: any) => {
    reject(new Error(`启动Python进程失败: ${error.message}`));
  });
}