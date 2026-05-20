"""DDDReminderOptimizer - 抗菌药物提醒疲劳优化系统

主入口CLI工具
"""
import argparse
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from data_adapter.config import load_config, Config
from data_adapter.adapter import DataAdapter
from analysis_engine import AnalysisEngine
from report_generator import CliReporter, SuggestionGenerator, ResultExporter
from utils.logging_config import setup_logging, get_logger
from utils.config_validator import validate_config, format_validation_errors


def cmd_analyze(args):
    """执行分析命令"""
    logger = get_logger(__name__)
    logger.info("开始分析...")

    # 加载配置
    config = load_config(args.config)

    # 验证配置
    validation_result = validate_config(args.config)
    if not validation_result.is_valid:
        error_msg = format_validation_errors(validation_result)
        logger.error(error_msg)
        print(error_msg, file=sys.stderr)
        return 1

    if validation_result.warnings:
        for warning in validation_result.warnings:
            logger.warning(warning)

    # 创建数据适配器
    adapter = DataAdapter(config)

    # 加载数据
    logger.info(f"加载DDD数据: {args.ddd}")
    logger.info(f"加载提醒数据: {args.reminder}")

    ddd_records, ddd_errors = adapter.load_ddd_data(args.ddd)
    logger.info(f"DDD数据加载完成: {len(ddd_records)}条记录")

    reminder_records, reminder_errors = adapter.load_reminder_data(args.reminder)
    logger.info(f"提醒数据加载完成: {len(reminder_records)}条记录")

    if ddd_errors:
        logger.warning(f"DDD数据有 {len(ddd_errors)} 个错误")
    if reminder_errors:
        logger.warning(f"提醒数据有 {len(reminder_errors)} 个错误")

    # 执行分析
    engine = AnalysisEngine(config)
    result = engine.analyze(ddd_records, reminder_records)

    # 创建CLI报告生成器
    reporter = CliReporter()

    # 打印报告
    reporter.print_header("DDD提醒优化分析报告")

    reporter.print_summary(
        total_reminders=result.total_reminders,
        total_ddd_consumption=result.total_ddd_consumption,
        avg_effectiveness_score=result.avg_effectiveness_score,
        inefficient_count=result.inefficient_count,
        total_count=result.total_aggregates
    )

    reporter.print_header("提醒有效性评分表")
    reporter.print_effectiveness_table(result.aggregates)

    if result.inefficient_items:
        reporter.print_header("低效提醒清单")
        reporter.print_inefficient_list(result.recommendations)

    # 导出结果
    if args.output:
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)

        exporter = ResultExporter(str(output_dir))

        # 导出CSV
        csv_path = exporter.export_inefficient_list_to_csv(result.recommendations)
        logger.info(f"低效清单已导出: {csv_path}")

        csv_effect = exporter.export_effectiveness_to_csv(result.aggregates)
        logger.info(f"有效性评分已导出: {csv_effect}")

        # 导出JSON
        json_data = {
            'total_reminders': result.total_reminders,
            'total_ddd_consumption': result.total_ddd_consumption,
            'avg_effectiveness_score': result.avg_effectiveness_score,
            'total_aggregates': result.total_aggregates,
            'inefficient_count': result.inefficient_count,
            'summary': engine.get_summary()
        }
        json_path = exporter.export_to_json(json_data)
        logger.info(f"分析结果已导出: {json_path}")

    reporter.print_success("分析完成！")

    return 0


def cmd_export(args):
    """执行导出命令"""
    logger = get_logger(__name__)

    if not args.input:
        logger.error("导出命令需要指定 --input 参数")
        return 1

    input_path = Path(args.input)
    if not input_path.exists():
        logger.error(f"输入文件不存在: {input_path}")
        return 1

    output_dir = Path(args.output) if args.output else Path(".")
    output_dir.mkdir(parents=True, exist_ok=True)

    exporter = ResultExporter(str(output_dir))

    # 根据format参数导出
    if args.format == 'csv' or args.format == 'all':
        logger.info("导出CSV...")
        # 读取JSON文件
        import json
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 这里需要传递正确的数据结构
        # 简化处理
        logger.info("CSV导出需要完整的分析结果文件")

    if args.format == 'json' or args.format == 'all':
        logger.info("导出JSON...")
        # JSON导出需要完整数据
        logger.info("JSON导出需要完整数据")

    return 0


def cmd_config_show(args):
    """显示配置命令"""
    config = load_config(args.config)

    print("=" * 60)
    print("DDDReminderOptimizer 配置信息")
    print("=" * 60)
    print(f"\n数据路径:")
    print(f"  DDD消耗CSV: {config.data_paths.ddd_consumption_csv}")
    print(f"  提醒日志CSV: {config.data_paths.reminder_log_csv}")
    print(f"  科室映射CSV: {config.data_paths.department_mapping_csv}")
    print(f"\n数据格式:")
    print(f"  编码: {config.data_format.csv_encoding}")
    print(f"  日期格式: {config.data_format.date_formats}")
    print(f"\n分析参数:")
    print(f"  EWMA alpha: {config.analysis.ewma_alpha}")
    print(f"  最小相关系数样本数: {config.analysis.min_correlation_samples}")
    print(f"  低效阈值: {config.analysis.inefficiency_threshold}")
    print(f"\n日志配置:")
    print(f"  级别: {config.logging.level}")
    print(f"  目录: {config.logging.log_dir}")
    print("=" * 60)

    return 0


def create_parser():
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description='DDDReminderOptimizer - 抗菌药物提醒疲劳优化系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  %(prog)s analyze --ddd data/ddd.csv --reminder data/reminder.csv
  %(prog)s analyze --ddd data/ddd.csv --reminder data/reminder.csv --output results/
  %(prog)s config-show
  %(prog)s export --input results.json --format csv
        """
    )

    parser.add_argument(
        '--config', '-c',
        default='config.yaml',
        help='配置文件路径 (默认: config.yaml)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='显示详细日志'
    )

    subparsers = parser.add_subparsers(dest='command', help='子命令')

    # analyze 子命令
    analyze_parser = subparsers.add_parser(
        'analyze',
        help='执行DDD提醒有效性分析'
    )
    analyze_parser.add_argument(
        '--ddd',
        required=True,
        help='DDD消耗CSV文件路径'
    )
    analyze_parser.add_argument(
        '--reminder',
        required=True,
        help='抗菌药物提醒日志CSV文件路径'
    )
    analyze_parser.add_argument(
        '--output', '-o',
        help='结果输出目录 (可选)'
    )

    # export 子命令
    export_parser = subparsers.add_parser(
        'export',
        help='导出分析结果'
    )
    export_parser.add_argument(
        '--input', '-i',
        required=True,
        help='分析结果JSON文件路径'
    )
    export_parser.add_argument(
        '--format', '-f',
        choices=['csv', 'json', 'all'],
        default='csv',
        help='导出格式 (默认: csv)'
    )
    export_parser.add_argument(
        '--output', '-o',
        help='输出目录 (默认: 当前目录)'
    )

    # config-show 子命令
    config_parser = subparsers.add_parser(
        'config-show',
        help='显示当前配置'
    )

    return parser


def main():
    """主函数"""
    parser = create_parser()
    args = parser.parse_args()

    # 加载配置（用于日志设置）
    config = load_config(args.config)

    # 设置日志（使用配置中的参数）
    setup_logging(
        verbose=args.verbose,
        log_dir=config.logging.log_dir,
        log_file=config.logging.log_file,
        log_level=config.logging.level,
        max_bytes=config.logging.max_bytes,
        backup_count=config.logging.backup_count
    )

    # 执行子命令
    if args.command == 'analyze':
        return cmd_analyze(args)
    elif args.command == 'export':
        return cmd_export(args)
    elif args.command == 'config-show':
        return cmd_config_show(args)
    else:
        # 没有子命令时显示帮助
        parser.print_help()
        return 0


if __name__ == '__main__':
    sys.exit(main())