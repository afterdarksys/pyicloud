# Build Scripts

This directory contains scripts for building dependencies from source.

## build-libimobiledevice.sh

Builds libimobiledevice and all its dependencies from source. This is useful for:
- Creating ADPM packages with custom-built libraries
- Platforms without pre-built packages
- Development and testing with latest upstream code
- Air-gapped systems

### Quick Start

```bash
# Build and install to ~/.local (default)
./scripts/build-libimobiledevice.sh

# Custom installation prefix
./scripts/build-libimobiledevice.sh --prefix /opt/libimobiledevice

# Use more CPU cores for faster builds
./scripts/build-libimobiledevice.sh --jobs 8

# Skip Python bindings
./scripts/build-libimobiledevice.sh --no-python
```

### What Gets Built

The script builds these components in order:

1. **libplist** - Library for handling Apple Property List files
2. **libimobiledevice-glue** - Common code used by libimobiledevice
3. **libusbmuxd** - Client library for usbmuxd daemon
4. **libimobiledevice** - Protocol library for iOS devices
5. **Python bindings** (optional) - Python wrappers using Cython

### Prerequisites

#### macOS
```bash
brew install autoconf automake libtool pkg-config
```

#### Ubuntu/Debian
```bash
sudo apt install build-essential git autoconf automake libtool \
    pkg-config libssl-dev python3-dev
```

#### RHEL/CentOS/Fedora
```bash
sudo yum install gcc make git autoconf automake libtool \
    pkgconfig openssl-devel python3-devel
```

### Options

```
--prefix PATH       Installation prefix (default: ~/.local)
--build-dir PATH    Build directory (default: ./build)
--jobs N, -j N      Number of parallel jobs (default: auto-detect)
--no-python         Skip Python bindings
--help, -h          Show help
```

### Environment Setup

After building, add these to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.):

```bash
export PATH="$HOME/.local/bin:$PATH"
export PKG_CONFIG_PATH="$HOME/.local/lib/pkgconfig:$PKG_CONFIG_PATH"

# macOS
export DYLD_LIBRARY_PATH="$HOME/.local/lib:$DYLD_LIBRARY_PATH"

# Linux
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"

# If Python bindings were built
export PYTHONPATH="$HOME/.local/lib/python3.x/site-packages:$PYTHONPATH"
```

### Verify Installation

```bash
# Check if idevice tools are available
export PATH="$HOME/.local/bin:$PATH"
idevice_id -l

# Test in Python (if bindings were built)
python3 -c "import imobiledevice; print('Success!')"
```

### Using with ADPM

After building, you can package the libraries for distribution:

```bash
# Build libraries from source
./scripts/build-libimobiledevice.sh --prefix /tmp/libimobiledevice-build

# Package them with ADPM
./adpm/examples/build-icloud-cli.sh
```

Or modify the ADPM build script to point to your custom-built libraries:

```bash
# In build-icloud-cli.sh, change LIB_PREFIX to your build location
LIB_PREFIX="$HOME/.local"
```

### Troubleshooting

#### Missing build tools
The script will tell you which tools are missing and how to install them.

#### Python bindings fail to build
Make sure you have Python development headers installed:
- macOS: Should be included with Python
- Linux: Install `python3-dev` or `python3-devel`

#### Library not found at runtime
Make sure you've set `DYLD_LIBRARY_PATH` (macOS) or `LD_LIBRARY_PATH` (Linux) to include the installation directory.

#### Permission denied
If installing to a system location, you may need to use `sudo`:
```bash
sudo ./scripts/build-libimobiledevice.sh --prefix /usr/local
```

### Build Directory Structure

```
build/
├── libplist/                  # Property list library source
├── libimobiledevice-glue/     # Common utilities source
├── libusbmuxd/                # USB multiplexer library source
└── libimobiledevice/          # Main library source
```

### Advanced Usage

#### Build specific version
```bash
cd build/libimobiledevice
git checkout v1.3.0
cd ../..
./scripts/build-libimobiledevice.sh
```

#### Clean rebuild
```bash
rm -rf build/
./scripts/build-libimobiledevice.sh
```

#### Cross-compilation
The script doesn't currently support cross-compilation, but you can modify it to add:
```bash
./configure --prefix=$INSTALL_PREFIX --host=aarch64-linux-gnu
```

### Integration with iCloud CLI

Once built, the iCloud CLI can use these libraries:

```bash
# Install iCloud CLI with device support
pip install -e ".[device]"

# Or set environment variables for testing
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"
icloud local devices
```

## Credits

- [libimobiledevice](https://github.com/libimobiledevice/libimobiledevice) - iOS communication library
- [libplist](https://github.com/libimobiledevice/libplist) - Property list parser
- Community contributors to the libimobiledevice project
