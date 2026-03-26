#!/usr/bin/env node

import { program } from 'commander';
import chalk from 'chalk';
import { analyzeCommand } from './commands/analyze';
import { batchCommand } from './commands/batch';
import { reportCommand } from './commands/report';

program
  .name('med-reconcile')
  .version('1.0.0')
  .description('入院用药重整遗漏检测器 - 自动比对患者门诊/既往用药与入院医嘱，检测慢病药物漏续方风险')
  .usage('<command> [options]')
  .addCommand(analyzeCommand);
program.addCommand(batchCommand);
program.addCommand(reportCommand);

program.on('command:*', () => {
  console.error(chalk.red(`错误：未知命令 '${program.args.join(' ')}'`));
  console.log(`运行 ${chalk.cyan('med-reconcile --help')} 查看可用命令`);
  process.exit(1);
});

program.on('--help', () => {
  console.log('');
  console.log(chalk.bold('示例用法：'));
  console.log(`  ${chalk.cyan('med-reconcile analyze')} --outpatient <文件> --admission <文件>`);
  console.log(`  ${chalk.cyan('med-reconcile batch')} --input <目录>`);
  console.log(`  ${chalk.cyan('med-reconcile report')} --input <JSON文件> --format md`);
  console.log('');
});

program.parse(process.argv);

if (!process.argv.slice(2).length) {
  program.outputHelp();
}