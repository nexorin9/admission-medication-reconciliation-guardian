"""
导出器测试
测试 JSON、Markdown、CSV 格式导出功能
"""

import json
import csv
import pytest
import tempfile
from pathlib import Path

from src.exporters.json_exporter import export_json
from src.exporters.markdown_exporter import export_markdown
from src.exporters.csv_exporter import export_csv


class TestJSONExporter:
    """测试 JSON 导出器"""

    def test_export_json_with_report_dict(self, sample_report_dict, sample_llm_advice):
        """测试使用字典导出 JSON"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_report.json"

            export_json(sample_report_dict, sample_llm_advice, str(output_path))

            assert output_path.exists()

            with open(output_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            assert "report" in data
            assert "llm_advice" in data
            assert data["report"]["patient_id"] == "TEST001"
            assert data["llm_advice"]["summary"] == "建议立即续方二甲双胍和培哚普利，密切监测血压血糖"

    def test_export_json_without_advice(self, sample_report_dict):
        """测试无 LLM 建议时导出 JSON"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_report_no_advice.json"

            export_json(sample_report_dict, None, str(output_path))

            assert output_path.exists()

            with open(output_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            assert data["llm_advice"] is None

    def test_export_json_creates_parent_dirs(self, sample_report_dict):
        """测试自动创建父目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "subdir" / "nested" / "test_report.json"

            export_json(sample_report_dict, None, str(output_path))

            assert output_path.exists()
            assert output_path.parent.exists()


class TestMarkdownExporter:
    """测试 Markdown 导出器"""

    def test_export_markdown_basic(self, sample_report_dict):
        """测试基本 Markdown 导出"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_report.md"

            export_markdown(sample_report_dict, None, str(output_path))

            assert output_path.exists()

            content = output_path.read_text(encoding="utf-8")

            # 验证标题
            assert "# 用药重整分析报告" in content

            # 验证患者信息
            assert "TEST001" in content
            assert "心内科" in content

            # 验证告警级别
            assert "🔴" in content
            assert "严重" in content

            # 验证重整评分
            assert "35/100" in content

    def test_export_markdown_with_omissions(self, sample_report_dict):
        """测试带漏续方的 Markdown 导出"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_report.md"

            export_markdown(sample_report_dict, None, str(output_path))

            content = output_path.read_text(encoding="utf-8")

            # 验证漏续方清单
            assert "## 漏续方清单" in content
            assert "二甲双胍" in content
            assert "培哚普利" in content

    def test_export_markdown_with_dosage_changes(self, sample_report_dict):
        """测试带剂量变化的 Markdown 导出"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_report.md"

            export_markdown(sample_report_dict, None, str(output_path))

            content = output_path.read_text(encoding="utf-8")

            # 验证剂量变化清单
            assert "## 剂量变化清单" in content
            assert "美托洛尔" in content
            assert "25mg" in content
            assert "12.5mg" in content

    def test_export_markdown_with_additions(self, sample_report_dict):
        """测试带新增药品的 Markdown 导出"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_report.md"

            export_markdown(sample_report_dict, None, str(output_path))

            content = output_path.read_text(encoding="utf-8")

            # 验证新增药品清单
            assert "## 新增药品清单" in content
            assert "甲泼尼龙" in content

    def test_export_markdown_with_llm_advice(self, sample_report_dict, sample_llm_advice):
        """测试带 LLM 建议的 Markdown 导出"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_report.md"

            export_markdown(sample_report_dict, sample_llm_advice, str(output_path))

            content = output_path.read_text(encoding="utf-8")

            # 验证 LLM 建议区块
            assert "## LLM 续方建议" in content
            assert "二甲双胍" in content
            assert "续方" in content
            assert "注意事项" in content

    def test_export_markdown_creates_parent_dirs(self, sample_report_dict):
        """测试自动创建父目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "subdir" / "nested" / "test_report.md"

            export_markdown(sample_report_dict, None, str(output_path))

            assert output_path.exists()


class TestCSVExporter:
    """测试 CSV 导出器"""

    def test_export_csv_with_omissions(self, sample_report_dict):
        """测试带漏续方的 CSV 导出"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_omissions.csv"

            export_csv(sample_report_dict, str(output_path))

            assert output_path.exists()

            with open(output_path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)

            # 验证表头
            assert rows[0] == ["患者ID", "药品名称", "ATC编码", "慢病分类", "重要性等级",
                               "门诊剂量", "门诊频次", "漏续原因", "风险描述"]

            # 验证数据行
            assert len(rows) == 3  # 表头 + 2条漏续方
            assert "二甲双胍" in rows[1]
            assert "培哚普利" in rows[2]

    def test_export_csv_without_omissions(self):
        """测试无漏续方时的 CSV 导出"""
        report_no_omissions = {
            "patient_id": "TEST004",
            "omissions": [],
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_no_omissions.csv"

            export_csv(report_no_omissions, str(output_path))

            assert output_path.exists()

            with open(output_path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)

            # 应该只有表头
            assert len(rows) == 1
            assert rows[0] == ["患者ID", "药品名称", "ATC编码", "慢病分类", "重要性等级",
                              "门诊剂量", "门诊频次", "漏续原因", "风险描述"]

    def test_export_csv_with_patient_id(self, sample_report_dict):
        """测试患者ID正确写入"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_omissions.csv"

            export_csv(sample_report_dict, str(output_path))

            with open(output_path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)

            # 每行都应包含患者ID
            for row in rows[1:]:
                assert row[0] == "TEST001"

    def test_export_csv_creates_parent_dirs(self, sample_report_dict):
        """测试自动创建父目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "subdir" / "nested" / "test_omissions.csv"

            export_csv(sample_report_dict, str(output_path))

            assert output_path.exists()


class TestExportIntegration:
    """测试导出器集成"""

    def test_all_exporters_handle_missing_report_fields(self):
        """测试导出器处理不完整报告数据"""
        minimal_report = {
            "patient_id": "TEST_MINIMAL",
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            # JSON 导出
            json_path = Path(tmpdir) / "minimal.json"
            export_json(minimal_report, None, str(json_path))
            assert json_path.exists()

            # Markdown 导出
            md_path = Path(tmpdir) / "minimal.md"
            export_markdown(minimal_report, None, str(md_path))
            assert md_path.exists()

            # CSV 导出
            csv_path = Path(tmpdir) / "minimal.csv"
            export_csv(minimal_report, str(csv_path))
            assert csv_path.exists()

    def test_export_with_empty_lists(self):
        """测试导出空列表的处理"""
        report_with_empty_lists = {
            "patient_id": "TEST_EMPTY",
            "omissions": [],
            "dosage_changes": [],
            "additions": [],
            "statistics": {
                "total_chronic_drugs": 0,
                "continued_drugs": 0,
                "omitted_drugs": 0,
                "dosage_changed_drugs": 0,
                "added_drugs": 0,
            },
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            # 应该正常导出，不会报错
            json_path = Path(tmpdir) / "empty.json"
            export_json(report_with_empty_lists, None, str(json_path))
            assert json_path.exists()

            md_path = Path(tmpdir) / "empty.md"
            export_markdown(report_with_empty_lists, None, str(md_path))
            assert md_path.exists()

            csv_path = Path(tmpdir) / "empty.csv"
            export_csv(report_with_empty_lists, str(csv_path))
            assert csv_path.exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])