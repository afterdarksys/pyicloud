#!/bin/bash
# Build libimobiledevice and dependencies from source
# Builds: libplist, libusbmuxd-glue, libusbmuxd, libimobiledevice, and Python bindings

set -e

# Configuration
BUILD_DIR="${BUILD_DIR:-$(pwd)/build}"
INSTALL_PREFIX="${INSTALL_PREFIX:-$HOME/.local}"
JOBS="${JOBS:-$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)}"

# Component versions
LIBPLIST_REPO="https://github.com/libimobiledevice/libplist.git"
LIBIMOBILEDEVICE_GLUE_REPO="https://github.com/libimobiledevice/libimobiledevice-glue.git"
LIBUSBMUXD_REPO="https://github.com/libimobiledevice/libusbmuxd.git"
LIBIMOBILEDEVICE_REPO="https://github.com/libimobiledevice/libimobiledevice.git"
PYLIBIMOBILEDEVICE_REPO="https://github.com/libimobiledevice/libimobiledevice"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Detect platform
detect_platform() {
    local os=$(uname -s | tr '[:upper:]' '[:lower:]')
    local arch=$(uname -m)

    case "$os" in
        darwin)
            case "$arch" in
                arm64|aarch64) echo "darwin-arm64" ;;
                x86_64) echo "darwin-x86_64" ;;
                *) echo "unknown" ;;
            esac
            ;;
        linux)
            case "$arch" in
                aarch64|arm64) echo "linux-aarch64" ;;
                x86_64) echo "linux-x86_64" ;;
                *) echo "unknown" ;;
            esac
            ;;
        *)
            echo "unknown"
            ;;
    esac
}

# Check for required build tools
check_dependencies() {
    local missing=()

    for cmd in git autoconf automake libtool pkg-config make gcc; do
        if ! command -v $cmd &> /dev/null; then
            missing+=("$cmd")
        fi
    done

    if [ ${#missing[@]} -gt 0 ]; then
        log_error "Missing required build tools: ${missing[*]}"
        echo
        echo "Install them with:"
        case "$(uname -s)" in
            Darwin)
                echo "  brew install autoconf automake libtool pkg-config"
                ;;
            Linux)
                if command -v apt &> /dev/null; then
                    echo "  sudo apt install build-essential git autoconf automake libtool pkg-config libssl-dev"
                elif command -v yum &> /dev/null; then
                    echo "  sudo yum install gcc make git autoconf automake libtool pkgconfig openssl-devel"
                fi
                ;;
        esac
        exit 1
    fi
}

# Check for Python development headers
check_python_dev() {
    log_info "Checking for Python development headers..."

    if python3-config --includes &> /dev/null; then
        log_info "Python development headers found"
        return 0
    else
        log_warn "Python development headers not found"
        log_warn "Python bindings will not be built"
        echo
        echo "To build Python bindings, install python3-dev:"
        case "$(uname -s)" in
            Darwin)
                echo "  (Usually included with Python on macOS)"
                ;;
            Linux)
                if command -v apt &> /dev/null; then
                    echo "  sudo apt install python3-dev"
                elif command -v yum &> /dev/null; then
                    echo "  sudo yum install python3-devel"
                fi
                ;;
        esac
        return 1
    fi
}

# Build a component
build_component() {
    local name=$1
    local repo=$2
    local branch=${3:-master}

    log_info "Building $name..."

    cd "$BUILD_DIR"

    # Clone or update repository
    if [ -d "$name" ]; then
        log_info "Updating $name repository..."
        cd "$name"
        git fetch origin
        git checkout "$branch"
        git pull
    else
        log_info "Cloning $name repository..."
        git clone "$repo" "$name"
        cd "$name"
        git checkout "$branch"
    fi

    # Clean previous builds
    if [ -f "Makefile" ]; then
        make clean || true
    fi

    # Generate build files
    if [ ! -f "configure" ]; then
        log_info "Running autogen.sh for $name..."
        ./autogen.sh
    fi

    # Configure
    log_info "Configuring $name..."
    PKG_CONFIG_PATH="$INSTALL_PREFIX/lib/pkgconfig:$PKG_CONFIG_PATH" \
    ./configure \
        --prefix="$INSTALL_PREFIX" \
        --enable-debug=no \
        --without-cython

    # Build
    log_info "Compiling $name (using $JOBS jobs)..."
    make -j"$JOBS"

    # Install
    log_info "Installing $name to $INSTALL_PREFIX..."
    make install

    log_info "$name build complete!"
    echo
}

# Build Python bindings using Cython
build_python_bindings() {
    log_info "Building Python bindings for libimobiledevice..."

    if ! check_python_dev; then
        log_warn "Skipping Python bindings"
        return 0
    fi

    # Check for Cython
    if ! command -v cython &> /dev/null; then
        log_info "Installing Cython..."
        pip3 install --user cython
    fi

    cd "$BUILD_DIR"

    if [ -d "libimobiledevice" ]; then
        cd libimobiledevice

        # Rebuild with Cython support
        log_info "Rebuilding libimobiledevice with Python bindings..."
        make clean || true

        PKG_CONFIG_PATH="$INSTALL_PREFIX/lib/pkgconfig:$PKG_CONFIG_PATH" \
        ./configure \
            --prefix="$INSTALL_PREFIX" \
            --enable-debug=no \
            --with-cython

        make -j"$JOBS"
        make install

        log_info "Python bindings installed!"
    else
        log_error "libimobiledevice not found in build directory"
        return 1
    fi
}

# Update dynamic linker cache and environment
setup_environment() {
    log_info "Setting up environment..."

    # Create pkg-config directory if needed
    mkdir -p "$INSTALL_PREFIX/lib/pkgconfig"

    # Update library cache on Linux
    if [ "$(uname -s)" = "Linux" ]; then
        if [ -w "/etc/ld.so.conf.d" ]; then
            echo "$INSTALL_PREFIX/lib" | sudo tee /etc/ld.so.conf.d/libimobiledevice.conf > /dev/null
            sudo ldconfig
        else
            log_warn "Cannot update system library cache (needs sudo)"
            log_warn "Add this to your shell profile:"
            echo "  export LD_LIBRARY_PATH=$INSTALL_PREFIX/lib:\$LD_LIBRARY_PATH"
        fi
    fi

    # Show environment setup
    echo
    log_info "Add these to your shell profile (~/.bashrc, ~/.zshrc, etc.):"
    echo
    echo "export PATH=\"$INSTALL_PREFIX/bin:\$PATH\""
    echo "export PKG_CONFIG_PATH=\"$INSTALL_PREFIX/lib/pkgconfig:\$PKG_CONFIG_PATH\""

    if [ "$(uname -s)" = "Darwin" ]; then
        echo "export DYLD_LIBRARY_PATH=\"$INSTALL_PREFIX/lib:\$DYLD_LIBRARY_PATH\""
    else
        echo "export LD_LIBRARY_PATH=\"$INSTALL_PREFIX/lib:\$LD_LIBRARY_PATH\""
    fi

    if check_python_dev; then
        echo "export PYTHONPATH=\"$INSTALL_PREFIX/lib/python$(python3 -c 'import sys; print(f\"{sys.version_info.major}.{sys.version_info.minor}\")')/site-packages:\$PYTHONPATH\""
    fi
}

# Main build process
main() {
    echo "========================================="
    echo "  libimobiledevice Build Script"
    echo "========================================="
    echo

    PLATFORM=$(detect_platform)
    log_info "Platform: $PLATFORM"
    log_info "Build directory: $BUILD_DIR"
    log_info "Install prefix: $INSTALL_PREFIX"
    log_info "Parallel jobs: $JOBS"
    echo

    # Check dependencies
    check_dependencies

    # Create build directory
    mkdir -p "$BUILD_DIR"

    # Build components in dependency order
    build_component "libplist" "$LIBPLIST_REPO"
    build_component "libimobiledevice-glue" "$LIBIMOBILEDEVICE_GLUE_REPO"
    build_component "libusbmuxd" "$LIBUSBMUXD_REPO"
    build_component "libimobiledevice" "$LIBIMOBILEDEVICE_REPO"

    # Optionally build Python bindings
    if [ "${BUILD_PYTHON:-yes}" = "yes" ]; then
        build_python_bindings
    fi

    # Setup environment
    setup_environment

    echo
    log_info "========================================="
    log_info "  Build Complete!"
    log_info "========================================="
    echo
    log_info "Installation location: $INSTALL_PREFIX"
    log_info "Binaries: $INSTALL_PREFIX/bin"
    log_info "Libraries: $INSTALL_PREFIX/lib"
    echo
    log_info "Verify installation:"
    echo "  export PATH=\"$INSTALL_PREFIX/bin:\$PATH\""
    echo "  idevice_id -l"
    echo
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --prefix)
            INSTALL_PREFIX="$2"
            shift 2
            ;;
        --build-dir)
            BUILD_DIR="$2"
            shift 2
            ;;
        --jobs|-j)
            JOBS="$2"
            shift 2
            ;;
        --no-python)
            BUILD_PYTHON=no
            shift
            ;;
        --help|-h)
            echo "Usage: $0 [options]"
            echo
            echo "Options:"
            echo "  --prefix PATH       Installation prefix (default: ~/.local)"
            echo "  --build-dir PATH    Build directory (default: ./build)"
            echo "  --jobs N, -j N      Number of parallel jobs (default: auto-detect)"
            echo "  --no-python         Skip Python bindings"
            echo "  --help, -h          Show this help"
            echo
            echo "Environment variables:"
            echo "  INSTALL_PREFIX      Same as --prefix"
            echo "  BUILD_DIR           Same as --build-dir"
            echo "  JOBS                Same as --jobs"
            echo
            exit 0
            ;;
        *)
            log_error "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Run main build
main
