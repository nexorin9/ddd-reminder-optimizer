@echo off
REM DDDReminderOptimizer - 抗菌药物提醒疲劳优化系统
REM 运行脚本

echo DDD提醒优化分析系统
echo ================================

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.8+
    exit /b 1
)

REM 检查依赖
python -c "import rich, pandas, numpy, yaml" >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖...
    pip install -r requirements.txt
)

REM 默认分析命令
if "%1"=="" (
    echo 用法: run.bat analyze [DDD_CSV] [REMINDER_CSV]
    echo 示例: run.bat analyze data\sample_ddd_consumption.csv data\sample_reminder_log.csv
    exit /b 0
)

REM 执行分析
if "%1"=="analyze" (
    if "%2"=="" (
        python main.py analyze --ddd data\sample_ddd_consumption.csv --reminder data\sample_reminder_log.csv
    ) else (
        if "%3"=="" (
            echo 错误: 需要同时提供DDD数据文件和提醒日志文件
            exit /b 1
        )
        python main.py analyze --ddd %2 --reminder %3 %4 %5 %6 %7 %8 %9
    )
    exit /b %errorlevel%
)

if "%1"=="config-show" (
    python main.py config-show
    exit /b %errorlevel%
)

if "%1"=="export" (
    python main.py export %2 %3 %4 %5 %6 %7 %8 %9
    exit /b %errorlevel%
)

echo 未知命令: %1
echo 可用命令: analyze, config-show, export
exit /b 1