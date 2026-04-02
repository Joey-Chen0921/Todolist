#!/bin/bash

# MyTodo - 个人任务管理系统启动脚本
# 支持 Linux/macOS 系统

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 变量
APP_NAME="MyTodo"
DEFAULT_PORT=5000
PYTHON_CMD=""
VENV_DIR="venv"
PID_FILE=".app.pid"

# 帮助信息
show_help() {
    echo -e "${BLUE}${APP_NAME} 启动脚本${NC}"
    echo ""
    echo "用法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  -p, --port PORT     指定端口号 (默认: ${DEFAULT_PORT})"
    echo "  -d, --daemon        后台运行模式"
    echo "  -s, --stop          停止正在运行的应用"
    echo "  -r, --restart       重启应用"
    echo "  -v, --venv          使用虚拟环境"
    echo "  -h, --help          显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0                  # 前台启动"
    echo "  $0 -d               # 后台启动"
    echo "  $0 -p 8080          # 指定端口 8080"
    echo "  $0 -d -p 8080 -v    # 后台启动，端口 8080，使用虚拟环境"
    echo "  $0 -s               # 停止应用"
    exit 0
}

# 打印带颜色的消息
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查 Python 环境
check_python() {
    log_info "检查 Python 环境..."

    # 尝试 python3，然后 python
    if command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
    elif command -v python &> /dev/null; then
        PYTHON_CMD="python"
    else
        log_error "未找到 Python，请先安装 Python 3.8+"
        log_info "Ubuntu/Debian: sudo apt install python3 python3-pip python3-venv"
        log_info "CentOS/RHEL:   sudo yum install python3 python3-pip"
        log_info "macOS:         brew install python3"
        exit 1
    fi

    # 检查 Python 版本
    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

    if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 8 ]); then
        log_error "Python 版本过低: $PYTHON_VERSION，需要 Python 3.8+"
        exit 1
    fi

    log_info "Python 版本: $($PYTHON_CMD --version)"
}

# 检查并创建虚拟环境
setup_venv() {
    if [ "$USE_VENV" = false ]; then
        return
    fi

    log_info "检查虚拟环境..."

    if [ ! -d "$VENV_DIR" ]; then
        log_info "创建虚拟环境..."
        $PYTHON_CMD -m venv $VENV_DIR
        log_info "虚拟环境已创建: $VENV_DIR"
    fi

    # 激活虚拟环境
    source "$VENV_DIR/bin/activate"
    PYTHON_CMD="python"

    log_info "虚拟环境已激活"
}

# 安装依赖
install_dependencies() {
    log_info "检查依赖..."

    if [ ! -f "requirements.txt" ]; then
        log_error "未找到 requirements.txt 文件"
        exit 1
    fi

    # 检查关键包是否已安装
    if ! $PYTHON_CMD -c "import flask" 2>/dev/null; then
        log_info "安装依赖包..."
        $PYTHON_CMD -m pip install --upgrade pip -q
        $PYTHON_CMD -m pip install -r requirements.txt -q
        log_info "依赖安装完成"
    else
        log_info "依赖已安装"
    fi
}

# 创建必要目录
create_directories() {
    log_info "检查目录结构..."

    mkdir -p static/uploads
    mkdir -p tests

    log_info "目录结构检查完成"
}

# 检查端口是否被占用
check_port() {
    local port=$1

    # 检查端口是否被占用
    if command -v lsof &> /dev/null; then
        if lsof -i :$port &> /dev/null; then
            return 1
        fi
    elif command -v ss &> /dev/null; then
        if ss -tlnp | grep -q ":$port "; then
            return 1
        fi
    elif command -v netstat &> /dev/null; then
        if netstat -tlnp | grep -q ":$port "; then
            return 1
        fi
    fi

    return 0
}

# 查找可用端口
find_available_port() {
    local port=$1

    while ! check_port $port; do
        log_warn "端口 $port 已被占用，尝试下一个端口..."
        port=$((port + 1))
    done

    echo $port
}

# 停止应用
stop_app() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat $PID_FILE)
        if kill -0 $pid 2>/dev/null; then
            log_info "停止应用 (PID: $pid)..."
            kill $pid
            rm -f $PID_FILE
            log_info "应用已停止"
        else
            log_warn "进程 $pid 不存在，清理 PID 文件"
            rm -f $PID_FILE
        fi
    else
        # 尝试通过进程名查找
        local pid=$(ps aux | grep "[p]ython.*app.py" | awk '{print $2}')
        if [ -n "$pid" ]; then
            log_info "停止应用 (PID: $pid)..."
            kill $pid
            log_info "应用已停止"
        else
            log_warn "未找到运行中的应用"
        fi
    fi
}

# 启动应用
start_app() {
    local port=$1
    local daemon=$2

    # 检查端口
    if ! check_port $port; then
        local new_port=$(find_available_port $port)
        log_warn "端口 $port 已被占用，使用端口 $new_port"
        port=$new_port
    fi

    log_info "启动 ${APP_NAME}..."
    log_info "访问地址: http://localhost:$port"

    if [ "$daemon" = true ]; then
        # 后台运行
        nohup $PYTHON_CMD app.py --port $port > app.log 2>&1 &
        local pid=$!
        echo $pid > $PID_FILE
        log_info "应用已在后台启动 (PID: $pid)"
        log_info "日志文件: app.log"
        log_info "停止应用: $0 -s"
    else
        # 前台运行
        $PYTHON_CMD app.py --port $port
    fi
}

# 解析参数
PORT=$DEFAULT_PORT
DAEMON=false
USE_VENV=false
ACTION="start"

while [[ $# -gt 0 ]]; do
    case $1 in
        -p|--port)
            PORT="$2"
            shift 2
            ;;
        -d|--daemon)
            DAEMON=true
            shift
            ;;
        -s|--stop)
            ACTION="stop"
            shift
            ;;
        -r|--restart)
            ACTION="restart"
            shift
            ;;
        -v|--venv)
            USE_VENV=true
            shift
            ;;
        -h|--help)
            show_help
            ;;
        *)
            log_error "未知选项: $1"
            show_help
            ;;
    esac
done

# 主流程
case $ACTION in
    stop)
        check_python
        stop_app
        ;;
    restart)
        check_python
        stop_app
        sleep 1
        setup_venv
        install_dependencies
        create_directories
        start_app $PORT $DAEMON
        ;;
    start)
        check_python
        setup_venv
        install_dependencies
        create_directories
        start_app $PORT $DAEMON
        ;;
esac
