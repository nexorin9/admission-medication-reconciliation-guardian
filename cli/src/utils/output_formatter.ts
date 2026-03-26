import chalk from 'chalk';

interface AnalysisResult {
  patientId: string;
  alertLevel: string;
  reconciliationScore: number;
  omissions: Array<{
    drugName: string;
    atcCategory: string;
    importanceLevel: string;
    outpatientDosage?: string;
    reason: string;
  }>;
  dosageChanges: Array<{
    drugName: string;
    originalDosage: string;
    newDosage: string;
    changeRatio: number;
  }>;
  additions: Array<{
    drugName: string;
    atcCategory: string;
    admissionDosage: string;
  }>;
}

interface BatchResult {
  patientId: string;
  success: boolean;
  outputPath?: string;
  error?: string;
  alertLevel?: string;
  score?: number;
}

/**
 * Format analysis result for console output
 */
export function formatAnalysisOutput(result: any, format: string = 'all'): string {
  if (format === 'json') {
    return JSON.stringify(result, null, 2);
  }

  const lines: string[] = [];

  // Header
  lines.push(chalk.bold.blue('\n📋 用药重整分析报告'));
  lines.push(chalk.blue('=' .repeat(50)));
  lines.push(chalk.bold(`\n患者ID: ${result.patientId}`));

  // Alert level
  const alertColor = result.alertLevel === '严重' ? 'red' :
                     result.alertLevel === '警告' ? 'yellow' : 'green';
  lines.push(chalk.bold[`${alertColor}`](`\n告警级别: ${result.alertLevel}`));
  lines.push(`重整评分: ${result.reconciliationScore}/100`);

  // Omissions
  if (result.omissions && result.omissions.length > 0) {
    lines.push(chalk.red('\n⚠️ 漏续方药品 (高风险):'));
    for (const omission of result.omissions) {
      const importance = omission.importanceLevel === '高' ? chalk.red('🔴') :
                         omission.importanceLevel === '中' ? chalk.yellow('🟡') : '🟢';
      lines.push(`  ${importance} ${omission.drugName} (${omission.atcCategory})`);
      if (omission.outpatientDosage) {
        lines.push(chalk.gray(`     原剂量: ${omission.outpatientDosage}`));
      }
      lines.push(chalk.gray(`     原因: ${omission.reason}`));
    }
  }

  // Dosage changes
  if (result.dosageChanges && result.dosageChanges.length > 0) {
    lines.push(chalk.yellow('\n⚡ 剂量变化:'));
    for (const change of result.dosageChanges) {
      const arrow = change.changeRatio > 0 ? '↑' : '↓';
      lines.push(`  ${arrow} ${change.drugName}`);
      lines.push(chalk.gray(`     ${change.originalDosage} → ${change.newDosage} (${Math.abs(change.changeRatio * 100).toFixed(0)}%)`));
    }
  }

  // Additions
  if (result.additions && result.additions.length > 0) {
    lines.push(chalk.green('\n➕ 新增药品:'));
    for (const addition of result.additions) {
      lines.push(`  • ${addition.drugName} (${addition.atcCategory})`);
      lines.push(chalk.gray(`     入院剂量: ${addition.admissionDosage}`));
    }
  }

  // Summary
  const summary = result.summary || {};
  lines.push(chalk.blue('\n📊 统计摘要:'));
  lines.push(`  总漏续方: ${summary.totalOmissions || 0}`);
  lines.push(`  高风险漏续方: ${summary.highRiskOmissions || 0}`);
  lines.push(`  剂量变化: ${summary.totalDosageChanges || 0}`);
  lines.push(`  新增药品: ${summary.totalAdditions || 0}`);

  return lines.join('\n');
}

/**
 * Format batch analysis summary
 */
export function formatBatchSummary(results: BatchResult[]): string {
  const lines: string[] = [];

  const total = results.length;
  const success = results.filter(r => r.success).length;
  const failed = total - success;

  const severe = results.filter(r => r.alertLevel === '严重').length;
  const warning = results.filter(r => r.alertLevel === '警告').length;
  const normal = results.filter(r => r.alertLevel === '提示').length;

  lines.push(chalk.blue(`  总患者数: ${chalk.bold(total.toString())}`));
  lines.push(chalk.green(`  分析成功: ${success}`));
  lines.push(chalk.red(`  分析失败: ${failed}`));

  lines.push(chalk.blue('\n  告警分布:'));
  lines.push(chalk.red(`    严重: ${severe}`));
  lines.push(chalk.yellow(`    警告: ${warning}`));
  lines.push(chalk.green(`    提示: ${normal}`));

  // Average score
  const scores = results.filter(r => r.success && r.score !== undefined).map(r => r.score!);
  if (scores.length > 0) {
    const avgScore = (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(1);
    lines.push(chalk.blue(`\n  平均重整评分: ${avgScore}/100`));
  }

  return lines.join('\n');
}

/**
 * Format report output in different formats
 */
export function formatReportOutput(report: any, format: string = 'text'): string {
  switch (format) {
    case 'json':
      return JSON.stringify(report, null, 2);

    case 'md':
      return formatReportMarkdown(report);

    case 'text':
    default:
      return formatReportText(report);
  }
}

function formatReportMarkdown(report: any): string {
  const lines: string[] = [];

  lines.push(`# 用药重整分析报告\n`);
  lines.push(`**患者ID**: ${report.patientId}\n`);
  lines.push(`**分析时间**: ${report.analysisTime || new Date().toISOString()}\n`);
  lines.push(`**告警级别**: ${report.alertLevel}\n`);
  lines.push(`**重整评分**: ${report.reconciliationScore}/100\n`);

  if (report.omissions?.length > 0) {
    lines.push(`\n## 漏续方药品\n`);
    lines.push(`| 药品名称 | ATC分类 | 重要性 | 原剂量 | 原因 |`);
    lines.push(`|---------|---------|--------|--------|------|`);
    for (const item of report.omissions) {
      lines.push(`| ${item.drugName} | ${item.atcCategory} | ${item.importanceLevel} | ${item.outpatientDosage || '-'} | ${item.reason} |`);
    }
  }

  if (report.dosageChanges?.length > 0) {
    lines.push(`\n## 剂量变化\n`);
    lines.push(`| 药品名称 | 原剂量 | 新剂量 | 变化幅度 |`);
    lines.push(`|---------|--------|--------|----------|`);
    for (const item of report.dosageChanges) {
      lines.push(`| ${item.drugName} | ${item.originalDosage} | ${item.newDosage} | ${(item.changeRatio * 100).toFixed(0)}% |`);
    }
  }

  if (report.additions?.length > 0) {
    lines.push(`\n## 新增药品\n`);
    lines.push(`| 药品名称 | ATC分类 | 入院剂量 |`);
    lines.push(`|---------|---------|----------|`);
    for (const item of report.additions) {
      lines.push(`| ${item.drugName} | ${item.atcCategory} | ${item.admissionDosage} |`);
    }
  }

  return lines.join('\n');
}

function formatReportText(report: any): string {
  return formatAnalysisOutput(report, 'text');
}