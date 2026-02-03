# iCloud CLI

A fully-featured command-line interface for iCloud, built with Python. Access your iCloud devices, photos, drive, contacts, and calendar from the terminal.

## Features

### Cloud Services (Always Available)
- **Device Management** - Find My iPhone functionality (locate, play sound, lost mode)
- **Photo Library** - Browse albums and download photos
- **iCloud Drive** - Upload, download, and manage files
- **Contacts** - List and search contacts
- **Calendar** - View upcoming events
- **Secure Authentication** - 2FA/2SA support with keyring credential storage

### Local Device Management (Optional)
- **Connected Devices** - Manage USB/WiFi connected iPhones/iPads
- **App Management** - List and manage installed applications
- **Device Information** - Detailed hardware and software information
- **File System Access** - Direct device file access (coming soon)
- **Backup/Restore** - Device backup and restore (coming soon)

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Choose Your Installation

The CLI uses an **intelligent installer** that lets you choose which features to install:

#### Option 1: Cloud Services Only (Recommended for most users)
```bash
# Install base package (no complex dependencies)
pip install -e .
```

This installs:
- ✓ iCloud web services (Find My, Photos, Drive, Contacts, Calendar)
- ✓ Works on any platform
- ✓ No C dependencies or complex setup

#### Option 2: Cloud + Local Device Management
```bash
# Install with USB/WiFi device support
pip install -e ".[device]"
```

This adds:
- ✓ All cloud features
- ✓ Direct device communication (pymobiledevice3)
- ✓ USB/WiFi connected device management

#### Option 3: Everything
```bash
# Install all features
pip install -e ".[full]"
```

#### Option 4: ADPM Installer (Zero External Dependencies)
```bash
# Download and run self-extracting installer
./icloud-cli-installer
```

**ADPM** (AfterDark Package Manager) bundles all dependencies including C libraries:
- ✓ No pip, no homebrew, no apt required
- ✓ Pre-compiled libimobiledevice included
- ✓ Self-extracting single-file installer
- ✓ Perfect for air-gapped systems

See [`adpm/README.md`](adpm/README.md) for building your own ADPM packages.

#### Option 5: Build from Source (Advanced)
```bash
# Build libimobiledevice and dependencies from source
./scripts/build-libimobiledevice.sh

# Then install iCloud CLI
pip install -e ".[device]"
```

**Building from source** is useful for:
- ✓ Latest upstream code and features
- ✓ Custom compilation flags and optimizations
- ✓ Platforms without pre-built binaries
- ✓ Development and debugging

See [`scripts/README.md`](scripts/README.md) for detailed build instructions.

### Check What's Installed

```bash
# See available features
icloud features
```

This shows what's installed and how to add missing features.

## Quick Start

### 1. Login

```bash
icloud login
```

You'll be prompted for your Apple ID and password. The CLI supports:
- Two-factor authentication (2FA)
- Two-step authentication (2SA)
- China mainland accounts (use `--china` flag)

### 2. Check Status

```bash
icloud status
```

### 3. Check Available Features

```bash
icloud features
```

This shows which features are installed and how to enable optional ones.

### 4. Use Commands

```bash
# List devices
icloud devices list

# Get device location
icloud devices locate 0

# List photo albums
icloud photos albums

# Download album
icloud photos download "Screenshots" -o ~/Downloads

# List iCloud Drive files
icloud drive ls /

# Upload file
icloud drive upload myfile.txt /Documents/myfile.txt

# List contacts
icloud contacts list

# View calendar
icloud calendar events --days 7

# Local device management (if installed with [device] or [full])
icloud local devices        # List USB/WiFi connected devices
icloud local info           # Detailed device information
icloud local apps           # List installed apps
```

## Commands

### Authentication

```bash
icloud login [--username EMAIL] [--china]  # Login to iCloud
icloud logout                              # Logout and clear credentials
icloud status                              # Check authentication status
icloud features                            # Show available features
```

### Devices (Find My)

```bash
icloud devices list                        # List all devices
icloud devices locate <index>              # Get device location
icloud devices status <index>              # Get device status
icloud devices sound <index> [-m MSG]      # Play sound on device
icloud devices lost-mode <index> -m MSG    # Enable lost mode
```

### Photos

```bash
icloud photos albums                       # List photo albums
icloud photos download <album> [-o DIR]    # Download album
icloud photos info <album>                 # Album information
```

Options:
- `--output, -o` - Output directory
- `--version, -v` - Photo version (original, medium, thumb)
- `--limit, -l` - Limit number of photos

### iCloud Drive

```bash
icloud drive ls [path]                     # List files
icloud drive download <path> [-o OUTPUT]   # Download file
icloud drive upload <local> <remote>       # Upload file
icloud drive mkdir <path>                  # Create directory
icloud drive delete <path>                 # Delete file/folder
```

### Contacts

```bash
icloud contacts list [-s SEARCH] [-l N]    # List contacts
icloud contacts info <name>                # Contact details
```

### Calendar

```bash
icloud calendar events [--days N]          # List upcoming events
icloud calendar today                      # Today's events
```

### Local Device Management (Optional)

Available when installed with `[device]` or `[full]` extras:

```bash
icloud local devices                       # List USB/WiFi connected devices
icloud local info                          # Detailed device information
icloud local apps                          # List installed applications
icloud local backup [-o DIR]               # Backup device (coming soon)
icloud local syslog                        # Stream system log (coming soon)
icloud local screenshot                    # Take screenshot (coming soon)
```

**Note:** These commands require a device to be connected via USB or WiFi sync.

## Configuration

### Credential Storage

Credentials are securely stored in your system keyring (macOS Keychain, Windows Credential Manager, Linux Secret Service).

### Session Management

Sessions are saved in `~/.icloud-cli/` and persist for approximately two months.

## Examples

### Find Your iPhone

```bash
# List all devices
icloud devices list

# Locate your iPhone (device index 0)
icloud devices locate 0

# Play a sound on your iPhone
icloud devices sound 0 -m "Found it!"

# Enable lost mode
icloud devices lost-mode 0 -m "Please call me" -p "+1234567890"
```

### Download Photos

```bash
# See all albums
icloud photos albums

# Download screenshots
icloud photos download "Screenshots" -o ~/Desktop/Screenshots

# Download first 10 photos only
icloud photos download "All Photos" -o ~/Photos -l 10
```

### Manage iCloud Drive

```bash
# Browse root directory
icloud drive ls /

# Browse Documents folder
icloud drive ls /Documents

# Upload a file
icloud drive upload report.pdf /Documents/report.pdf

# Download a file
icloud drive download /Documents/report.pdf -o ~/Downloads/report.pdf

# Create a folder
icloud drive mkdir /Projects/NewProject
```

### Search Contacts

```bash
# List first 50 contacts
icloud contacts list

# Search for a contact
icloud contacts list -s "John"

# Get full contact details
icloud contacts info "John Smith"
```

### View Calendar

```bash
# View next 7 days
icloud calendar events

# View next 30 days
icloud calendar events --days 30

# View today's events
icloud calendar today
```

## Troubleshooting

### Authentication Issues

If you encounter authentication issues:

1. Clear saved session: `icloud logout`
2. Login again: `icloud login`
3. Make sure 2FA codes are entered correctly

### China Mainland Accounts

If you have an Apple ID registered in mainland China, use:

```bash
icloud login --china
```

### Session Expired

If your session expires, simply run any command and you'll be prompted to re-authenticate.

## Development

### Project Structure

```
pyicloud/
├── src/
│   └── icloud_cli/
│       ├── __init__.py
│       ├── cli.py              # Main CLI entry point
│       ├── auth.py             # Authentication manager
│       └── commands/
│           ├── __init__.py
│           ├── devices.py      # Device commands
│           ├── photos.py       # Photo commands
│           ├── drive.py        # Drive commands
│           ├── contacts.py     # Contact commands
│           └── calendar.py     # Calendar commands
├── pyproject.toml
├── requirements.txt
└── README.md
```

### Tech Stack

- **pyicloud** - iCloud API wrapper
- **click** - CLI framework
- **rich** - Beautiful terminal output
- **keyring** - Secure credential storage
- **ADPM** - AfterDark Package Manager for dependency bundling (optional)

## Security

- Credentials are stored securely in your system keyring
- Sessions are saved locally in `~/.icloud-cli/`
- Two-factor authentication is fully supported
- No credentials are sent to third parties

## License

MIT

## Credits

- Built on top of the excellent [pyicloud](https://github.com/picklepete/pyicloud) library by picklepete
- ADPM (AfterDark Package Manager) - Homage to Todd Bennett III, unixeng
- Local device support powered by [pymobiledevice3](https://github.com/doronz88/pymobiledevice3)

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.
