import { Command } from 'commander';
import chalk from 'chalk';
import * as fs from 'fs';
import * as path from 'path';
import { formatReportOutput } from '../utils/output_formatter';

export const reportCommand = new Command('report')
  .description('从 JSON 报告文件生成可视化文本报告')
  .requiredOption('--input <path>', 'JSON 报告文件路径')
  .option('--format <type>', '输出格式 (text|json|md|csv)', 'text')
  .option('--output <path>', '输出文件路径 (可选)')
  .action(async (options) => {
    console.log(chalk.bold.blue('\n📄 报告生成器'));
    console.log(chalk.blue('=' .repeat(50)));

    // Validate input file exists
    if (!fs.existsSync(options.input)) {
      console.error(chalk.red(`错误：报告文件不存在: ${options.input}`));
      process.exit(1);
    }

    try {
      // Read and parse JSON report
      const reportContent = fs.readFileSync(options.input, 'utf-8');
      const report = JSON.parse(reportContent);

      // For CSV format, we need to export from the original report structure
      if (options.format === 'csv') {
        // CSV export is handled by the Python backend, not by formatReportOutput
        console.log(chalk.yellow('CSV 格式需要在分析时通过 --format csv 参数导出'));
        console.log(chalk.gray('或使用: med-reconcile analyze --outpatient ... --admission ... --format csv'));
        return;
      }

      // Format output
      const formatted = formatReportOutput(report, options.format);

      if (options.output) {
        // Write to file
        const outputDir = path.dirname(options.output);
        if (!fs.existsSync(outputDir)) {
          fs.mkdirSync(outputDir, { recursive: true });
        }
        fs.writeFileSync(options.output, formatted);
        console.log(chalk.green('\n✅ 报告已保存至:'), chalk.cyan(options.output));
      } else {
        // Print to console
        console.log(formatted);
      }

    } catch (error: any) {
      console.error(chalk.red('\n❌ 报告生成失败:'), error.message);
      process.exit(1);
    }
  });