import { Command } from 'commander';
import chalk from 'chalk';
import * as fs from 'fs';
import * as path from 'path';
import { loadEnvConfig } from '../utils/llm_config';
import { runPythonAnalysis } from '../utils/python_runner';
import { formatBatchSummary } from '../utils/output_formatter';

interface BatchResult {
  patientId: string;
  success: boolean;
  outputPath?: string;
  error?: string;
  alertLevel?: string;
  score?: number;
}

export const batchCommand = new Command('batch')
  .description('批量分析目录下所有患者数据')
  .requiredOption('--input <directory>', '包含患者数据文件的目录路径')
  .option('--output <directory>', '输出报告目录路径', './output/batch')
  .option('--llm <provider>', 'LLM 提供商 (openai|anthropic|dashscope)', 'dashscope')
  .option('--api-key <key>', 'API 密钥')
  .option('--no-llm', '跳过 LLM 建议生成')
  .option('--pattern <glob>', '文件匹配模式', '*.json')
  .option('--parallel <number>', '并行分析数量', '3')
  .action(async (options) => {
    console.log(chalk.bold.blue('\n📦 批量用药重整分析'));
    console.log(chalk.blue('=' .repeat(50)));

    const config = loadEnvConfig(options.llm, options.apiKey);
    console.log(chalk.gray(`LLM 提供商: ${config.llmProvider}`));
    console.log(chalk.gray(`并行数量: ${options.parallel}`));

    // Validate input directory
    if (!fs.existsSync(options.input)) {
      console.error(chalk.red(`错误：输入目录不存在: ${options.input}`));
      process.exit(1);
    }

    // Find patient data files
    const files = fs.readdirSync(options.input)
      .filter(f => f.endsWith('.json') && !f.startsWith('sample_'))
      .map(f => path.join(options.input, f));

    if (files.length === 0) {
      console.error(chalk.yellow('警告：未找到患者数据文件'));
      process.exit(0);
    }

    console.log(chalk.green(`\n找到 ${files.length} 个患者数据文件`));

    // Create output directory
    if (!fs.existsSync(options.output)) {
      fs.mkdirSync(options.output, { recursive: true });
    }

    // Group files by patient (outpatient and admission pairs)
    const patientMap = new Map<string, { outpatient?: string; admission?: string }>();

    for (const file of files) {
      const filename = path.basename(file);
      const baseName = filename.replace(/_(outpatient|admission)\.json$/, '');
      const type = filename.includes('outpatient') ? 'outpatient' : 'admission';

      if (!patientMap.has(baseName)) {
        patientMap.set(baseName, {});
      }
      patientMap.get(baseName)![type] = file;
    }

    // Run batch analysis
    const results: BatchResult[] = [];
    const parallelCount = Math.min(parseInt(options.parallel), files.length);

    console.log(chalk.yellow(`\n⏳ 开始批量分析 (并行数: ${parallelCount})...`));
    console.log(chalk.blue('-'.repeat(50)));

    let completed = 0;
    for (const [patientId, files] of patientMap) {
      if (!files.outpatient || !files.admission) {
        results.push({
          patientId,
          success: false,
          error: '缺少门诊或入院数据文件'
        });
        completed++;
        continue;
      }

      try {
        const outputDir = path.join(options.output, patientId);
        if (!fs.existsSync(outputDir)) {
          fs.mkdirSync(outputDir, { recursive: true });
        }

        const args = [
          '--outpatient', files.outpatient,
          '--admission', files.admission,
          '--output', outputDir,
          '--llm', config.llmProvider
        ];

        if (options.llm === false) {
          args.push('--no-llm');
        }

        const result = await runPythonAnalysis(args);

        results.push({
          patientId,
          success: true,
          outputPath: outputDir,
          alertLevel: result.alertLevel,
          score: result.reconciliationScore
        });

        completed++;
        const progress = Math.round((completed / patientMap.size) * 100);
        console.log(chalk.green(`  [${progress}%] ${patientId} - ${result.alertLevel} (${result.reconciliationScore}分)`));

      } catch (error: any) {
        results.push({
          patientId,
          success: false,
          error: error.message
        });
        completed++;
        console.log(chalk.red(`  [ERROR] ${patientId} - ${error.message}`));
      }
    }

    // Display summary
    const summary = formatBatchSummary(results);
    console.log(chalk.blue('\n' + '='.repeat(50)));
    console.log(chalk.bold.blue('\n📊 批量分析结果汇总'));
    console.log(summary);

    // Save summary report
    const summaryPath = path.join(options.output, 'batch_summary.json');
    fs.writeFileSync(summaryPath, JSON.stringify(results, null, 2));
    console.log(chalk.blue('\n📁 汇总报告已保存至:'), chalk.cyan(summaryPath));
  });