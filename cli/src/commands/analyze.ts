import { Command } from 'commander';
import chalk from 'chalk';
import { loadEnvConfig } from '../utils/llm_config';
import { runPythonAnalysis } from '../utils/python_runner';
import { formatAnalysisOutput } from '../utils/output_formatter';

export const analyzeCommand = new Command('analyze')
  .description('分析单个患者的门诊处方与入院医嘱用药重整情况')
  .requiredOption('--outpatient <path>', '门诊处方 JSON 文件路径')
  .requiredOption('--admission <path>', '入院医嘱 JSON 文件路径')
  .option('--output <path>', '输出报告目录路径', './output')
  .option('--llm <provider>', 'LLM 提供商 (openai|anthropic|dashscope)', 'dashscope')
  .option('--api-key <key>', 'API 密钥')
  .option('--no-llm', '跳过 LLM 建议生成')
  .option('--format <type>', '输出格式 (json|md|csv|all)', 'all')
  .action(async (options) => {
    console.log(chalk.bold.blue('\n📋 入院用药重整遗漏检测'));
    console.log(chalk.blue('=' .repeat(50)));

    // Load environment config
    const config = loadEnvConfig(options.llm, options.apiKey);
    console.log(chalk.gray(`LLM 提供商: ${config.llmProvider}`));

    // Validate input files exist
    const fs = require('fs');
    if (!fs.existsSync(options.outpatient)) {
      console.error(chalk.red(`错误：门诊处方文件不存在: ${options.outpatient}`));
      process.exit(1);
    }
    if (!fs.existsSync(options.admission)) {
      console.error(chalk.red(`错误：入院医嘱文件不存在: ${options.admission}`));
      process.exit(1);
    }

    // Build output directory
    const outputDir = options.output;
    if (!fs.existsSync(outputDir)) {
      fs.mkdirSync(outputDir, { recursive: true });
    }

    try {
      console.log(chalk.yellow('\n⏳ 正在分析...'));

      const args = [
        '--outpatient', options.outpatient,
        '--admission', options.admission,
        '--output', outputDir,
        '--llm', config.llmProvider
      ];

      if (options.llm === false) {
        args.push('--no-llm');
      }

      const result = await runPythonAnalysis(args);

      console.log(chalk.green('\n✅ 分析完成！'));

      // Format and display output
      const formatted = formatAnalysisOutput(result, options.format);
      console.log(formatted);

      console.log(chalk.blue('\n📁 报告已保存至:'), chalk.cyan(outputDir));
    } catch (error: any) {
      console.error(chalk.red('\n❌ 分析失败:'), error.message);
      process.exit(1);
    }
  });