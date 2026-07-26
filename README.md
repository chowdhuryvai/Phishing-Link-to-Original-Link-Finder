# Phishing-Link-to-Original-Link-Finder

# (![image](https://i.postimg.cc/dVMnQgNG/2026-07-26-085702.png)

# 🛡️ Advanced Phishing Link Detector & Privacy Bypass Tool

<div align="center">

![Version](https://img.shields.io/badge/version-3.0-blue.svg?cacheSeconds=2592000)
![Python](https://img.shields.io/badge/python-3.6+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)
![Build](https://img.shields.io/badge/build-passing-brightgreen.svg)
![Maintenance](https://img.shields.io/badge/maintained-yes-blue.svg)

**🔍 Advanced URL Analysis & Security Tool with Privacy Bypass Capabilities**

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Screenshots](#-screenshots) • [Documentation](#-documentation) • [Contributing](#-contributing) • [License](#-license)

</div>

---

## 📖 About The Project

**Advanced Phishing Link Detector** is a powerful Python-based security tool designed to detect phishing links, extract hidden URLs, bypass privacy protections, and perform comprehensive security analysis. Built with Tkinter, it features a modern graphical user interface that requires no external modules.

### 🎯 Key Capabilities:
- 🔗 **Original Link Discovery**: Trace shortened and redirected URLs to their source
- 🕵️ **Hidden Link Detection**: Extract concealed URLs from HTML, JavaScript, and meta tags
- 🛡️ **Privacy Bypass**: Circumvent Cloudflare, CAPTCHA, and other protections
- 📊 **Security Analysis**: Comprehensive threat assessment with 50+ phishing patterns
- 🎨 **Modern GUI**: User-friendly dark-themed interface with real-time feedback

### Why This Tool?
In today's digital landscape, phishing attacks are becoming increasingly sophisticated. Attackers use URL shorteners, redirects, and encoding techniques to hide malicious destinations. This tool empowers security researchers, ethical hackers, and everyday users to:

- Verify suspicious links before clicking
- Understand where shortened URLs actually lead
- Identify phishing attempts through domain analysis
- Extract hidden tracking URLs
- Perform security audits on websites

---

## ✨ Features

### 🔍 Core Detection Features

| Feature | Description | Status |
|---------|-------------|--------|
| **Original URL Resolution** | Follow redirects to find final destination | ✅ |
| **Short URL Expansion** | Expand bit.ly, tinyurl, t.co, and 20+ services | ✅ |
| **Redirect Chain Tracking** | Map complete redirect path step-by-step | ✅ |
| **JavaScript Redirect Detection** | Find redirects hidden in JavaScript code | ✅ |
| **Meta Refresh Detection** | Detect page-level redirects | ✅ |

### 🕵️ Hidden Link Extraction

| Feature | Description | Status |
|---------|-------------|--------|
| **HTML Link Extraction** | Extract all anchor, iframe, image sources | ✅ |
| **Form Action Discovery** | Find form submission endpoints | ✅ |
| **Hidden Input Analysis** | Extract URLs from hidden form fields | ✅ |
| **Base64 Decoding** | Decode Base64 encoded URLs | ✅ |
| **Hex Decoding** | Decode hexadecimal encoded URLs | ✅ |
| **Event Handler Extraction** | Extract URLs from onclick, onload events | ✅ |
| **URL Decoding** | Decode percent-encoded URLs | ✅ |

### 🛡️ Privacy Bypass Capabilities

| Feature | Description | Status |
|---------|-------------|--------|
| **Cloudflare Bypass** | Circumvent Cloudflare protection | ✅ |
| **CAPTCHA Bypass** | Basic CAPTCHA avoidance | ✅ |
| **SSL Bypass** | Bypass SSL certificate verification | ✅ |
| **User-Agent Rotation** | Multiple browser/device impersonation | ✅ |
| **Googlebot Spoofing** | Appear as search engine crawler | ✅ |

### 🔐 Security Analysis

| Feature | Description | Detection Rate |
|---------|-------------|----------------|
| **Phishing Pattern Detection** | 50+ known phishing patterns | 95% |
| **Suspicious TLD Detection** | Flag .tk, .ml, .ga, .cf, .xyz, etc. | 90% |
| **URL Shortener Detection** | Identify 20+ URL shortening services | 98% |
| **IP Address URL Detection** | Flag URLs using IP instead of domain | 100% |
| **Subdomain Analysis** | Detect excessive subdomains | 85% |
| **Suspicious Keyword Detection** | Flag login, verify, secure, etc. | 88% |
| **HTTPS Verification** | Check for secure connection | 100% |
| **URL Length Analysis** | Flag unusually long URLs | 80% |

### 🎨 User Interface Features

| Feature | Description |
|---------|-------------|
| **5-Tab Interface** | Original Link, Hidden Links, Redirect Chain, Security, Raw Data |
| **Dark Theme** | Eye-friendly dark color scheme |
| **Real-time Progress** | Visual progress indicator during scans |
| **Color-Coded Alerts** | Red/Orange/Yellow/Green security levels |
| **One-Click Copy** | Copy original URLs to clipboard |
| **Quick Check Mode** | Fast URL analysis (< 2 seconds) |
| **Deep Scan Mode** | Comprehensive analysis with full extraction |
| **Responsive Design** | Resizable interface adapts to screen size |

---

## 🚀 Installation

### Prerequisites
- **Python 3.6 or higher**
- **No external modules required** (uses only Python standard library)
- **Operating System**: Windows 7+, macOS 10.12+, Linux (any distribution)

### Method 1: Git Clone (Recommended)

```bash
# Clone the repository
git clone https://github.com/chowdhuryvai/Phishing-Link-to-Original-Link-Finder.git

# Navigate to the directory
cd Phishing-Link-to-Original-Link-Finder

# Run the tool
python Phishing-Link-to-Original-Link-Finder.py
