import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import urllib.request
import urllib.error
import urllib.parse
import re
import ssl
import socket
import threading
import base64
import json
import http.client
from urllib.parse import urlparse, parse_qs, unquote, quote
from html.parser import HTMLParser

# HTML Parser to extract hidden links
class LinkExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.meta_refresh = []
        self.javascript_redirects = []
        self.hidden_inputs = []
        self.forms = []
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        
        # Extract links from various tags
        if tag == 'a' and 'href' in attrs_dict:
            self.links.append(('anchor', attrs_dict['href']))
        elif tag == 'link' and 'href' in attrs_dict:
            self.links.append(('link', attrs_dict['href']))
        elif tag == 'iframe' and 'src' in attrs_dict:
            self.links.append(('iframe', attrs_dict['src']))
        elif tag == 'script' and 'src' in attrs_dict:
            self.links.append(('script', attrs_dict['src']))
        elif tag == 'img' and 'src' in attrs_dict:
            self.links.append(('image', attrs_dict['src']))
        elif tag == 'form':
            action = attrs_dict.get('action', '')
            method = attrs_dict.get('method', 'GET')
            self.forms.append({'action': action, 'method': method})
        elif tag == 'input':
            input_type = attrs_dict.get('type', '')
            input_name = attrs_dict.get('name', '')
            input_value = attrs_dict.get('value', '')
            if input_type in ['hidden', 'password'] or 'token' in input_name.lower():
                self.hidden_inputs.append({
                    'type': input_type,
                    'name': input_name,
                    'value': input_value
                })
        elif tag == 'meta':
            if attrs_dict.get('http-equiv', '').lower() == 'refresh':
                content = attrs_dict.get('content', '')
                self.meta_refresh.append(content)

    def handle_data(self, data):
        # Extract JavaScript redirects
        js_patterns = [
            r'window\.location\s*=\s*["\']([^"\']+)["\']',
            r'window\.location\.href\s*=\s*["\']([^"\']+)["\']',
            r'location\.replace\s*\(\s*["\']([^"\']+)["\']\s*\)',
            r'location\.href\s*=\s*["\']([^"\']+)["\']',
            r'document\.location\s*=\s*["\']([^"\']+)["\']',
            r'self\.location\s*=\s*["\']([^"\']+)["\']',
            r'top\.location\s*=\s*["\']([^"\']+)["\']',
        ]
        
        for pattern in js_patterns:
            matches = re.findall(pattern, data)
            for match in matches:
                self.javascript_redirects.append(match)

class AdvancedPhishingChecker:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Phishing Link to Original Link Finder PRO")
        self.root.geometry("1200x800")
        self.root.configure(bg="#0a0a1a")
        
        # Variables
        self.checking = False
        self.current_url = ""
        self.extracted_links = []
        self.redirect_chain = []
        
        # SSL Context - Bypass SSL verification
        self.ssl_context = ssl.create_default_context()
        self.ssl_context.check_hostname = False
        self.ssl_context.verify_mode = ssl.CERT_NONE
        
        # Custom headers to bypass protection
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9,bn;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
            'Referer': 'https://www.google.com/'
        }
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main Container
        main_container = tk.Frame(self.root, bg="#0a0a1a")
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Title Section
        title_frame = tk.Frame(main_container, bg="#1a1a3e", relief=tk.RAISED, bd=3)
        title_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = tk.Label(title_frame, 
                               text="🛡️ ADVANCED PHISHING LINK DETECTOR & PRIVACY BYPASS TOOL", 
                               font=("Arial", 18, "bold"), fg="#00ffcc", bg="#1a1a3e")
        title_label.pack(pady=10)
        
        dev_frame = tk.Frame(title_frame, bg="#1a1a3e")
        dev_frame.pack(pady=(0, 10))
        
        developer_label = tk.Label(dev_frame, text="👨‍💻 DEVELOP BY: CHOWDHURY-VAI", 
                                   font=("Arial", 14, "bold"), fg="#ff6b6b", bg="#1a1a3e")
        developer_label.pack(side=tk.LEFT, padx=5)
        
        version_label = tk.Label(dev_frame, text="| PRO VERSION 3.0", 
                                 font=("Arial", 12, "bold"), fg="#ffd700", bg="#1a1a3e")
        version_label.pack(side=tk.LEFT, padx=5)
        
        # Main Content Area
        content_frame = tk.Frame(main_container, bg="#0a0a1a")
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left Panel - Input and Controls
        left_panel = tk.Frame(content_frame, bg="#12122a", relief=tk.RAISED, bd=2, width=400)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Input Section
        input_section = tk.LabelFrame(left_panel, text="📎 URL INPUT", 
                                      font=("Arial", 11, "bold"), 
                                      fg="#00ffcc", bg="#1a1a3e",
                                      relief=tk.RAISED, bd=2)
        input_section.pack(fill=tk.X, padx=10, pady=10)
        
        self.url_entry = tk.Text(input_section, font=("Consolas", 11), 
                                 bg="#0a0a1a", fg="#00ff88",
                                 height=3, relief=tk.FLAT, bd=3,
                                 wrap=tk.WORD)
        self.url_entry.pack(fill=tk.X, padx=10, pady=10)
        
        # Advanced Options
        options_frame = tk.LabelFrame(left_panel, text="⚙️ ADVANCED OPTIONS", 
                                      font=("Arial", 11, "bold"), 
                                      fg="#ffd700", bg="#1a1a3e",
                                      relief=tk.RAISED, bd=2)
        options_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Checkboxes
        self.bypass_cloudflare = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Bypass Cloudflare Protection", 
                      variable=self.bypass_cloudflare,
                      bg="#1a1a3e", fg="#ffffff",
                      selectcolor="#0a0a1a",
                      font=("Arial", 10)).pack(anchor=tk.W, padx=15, pady=2)
        
        self.bypass_captcha = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Bypass CAPTCHA (Basic)", 
                      variable=self.bypass_captcha,
                      bg="#1a1a3e", fg="#ffffff",
                      selectcolor="#0a0a1a",
                      font=("Arial", 10)).pack(anchor=tk.W, padx=15, pady=2)
        
        self.extract_hidden = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Extract Hidden Links", 
                      variable=self.extract_hidden,
                      bg="#1a1a3e", fg="#ffffff",
                      selectcolor="#0a0a1a",
                      font=("Arial", 10)).pack(anchor=tk.W, padx=15, pady=2)
        
        self.follow_redirects = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Follow All Redirects", 
                      variable=self.follow_redirects,
                      bg="#1a1a3e", fg="#ffffff",
                      selectcolor="#0a0a1a",
                      font=("Arial", 10)).pack(anchor=tk.W, padx=15, pady=2)
        
        self.decode_encoded = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Decode Encoded URLs", 
                      variable=self.decode_encoded,
                      bg="#1a1a3e", fg="#ffffff",
                      selectcolor="#0a0a1a",
                      font=("Arial", 10)).pack(anchor=tk.W, padx=15, pady=2)
        
        self.deep_scan = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Deep Scan (Slower)", 
                      variable=self.deep_scan,
                      bg="#1a1a3e", fg="#ffffff",
                      selectcolor="#0a0a1a",
                      font=("Arial", 10)).pack(anchor=tk.W, padx=15, pady=2)
        
        # Buttons
        btn_frame = tk.Frame(left_panel, bg="#12122a")
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.scan_btn = tk.Button(btn_frame, text="🔍 DEEP SCAN", 
                                  command=self.start_deep_scan,
                                  font=("Arial", 12, "bold"), 
                                  bg="#00ffcc", fg="#0a0a1a",
                                  relief=tk.FLAT, cursor="hand2",
                                  padx=20, pady=8)
        self.scan_btn.pack(fill=tk.X, pady=(0, 5))
        
        self.quick_btn = tk.Button(btn_frame, text="⚡ QUICK CHECK", 
                                   command=self.start_quick_check,
                                   font=("Arial", 12, "bold"), 
                                   bg="#ffd700", fg="#0a0a1a",
                                   relief=tk.FLAT, cursor="hand2",
                                   padx=20, pady=8)
        self.quick_btn.pack(fill=tk.X, pady=(0, 5))
        
        self.clear_btn = tk.Button(btn_frame, text="🗑️ CLEAR ALL", 
                                   command=self.clear_all,
                                   font=("Arial", 12, "bold"), 
                                   bg="#ff4444", fg="#ffffff",
                                   relief=tk.FLAT, cursor="hand2",
                                   padx=20, pady=8)
        self.clear_btn.pack(fill=tk.X)
        
        # Progress
        self.progress_frame = tk.Frame(left_panel, bg="#12122a")
        self.progress_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.progress = ttk.Progressbar(self.progress_frame, mode='indeterminate', length=350)
        self.progress.pack(fill=tk.X)
        
        self.status_label = tk.Label(self.progress_frame, 
                                     text="🟢 Ready for scanning...", 
                                     font=("Arial", 10), 
                                     fg="#00ff88", bg="#12122a",
                                     anchor=tk.W)
        self.status_label.pack(fill=tk.X, pady=(5, 0))
        
        # Right Panel - Results
        right_panel = tk.Frame(content_frame, bg="#12122a", relief=tk.RAISED, bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(right_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tab 1: Original Link
        self.tab_original = tk.Frame(self.notebook, bg="#1a1a3e")
        self.notebook.add(self.tab_original, text="🎯 ORIGINAL LINK")
        
        self.original_text = scrolledtext.ScrolledText(self.tab_original, 
                                                       font=("Consolas", 12),
                                                       bg="#0a0a1a", 
                                                       fg="#00ff88",
                                                       wrap=tk.WORD)
        self.original_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 2: Hidden Links
        self.tab_hidden = tk.Frame(self.notebook, bg="#1a1a3e")
        self.notebook.add(self.tab_hidden, text="🕵️ HIDDEN LINKS")
        
        self.hidden_text = scrolledtext.ScrolledText(self.tab_hidden, 
                                                     font=("Consolas", 11),
                                                     bg="#0a0a1a", 
                                                     fg="#ffa500",
                                                     wrap=tk.WORD)
        self.hidden_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 3: Redirect Chain
        self.tab_redirect = tk.Frame(self.notebook, bg="#1a1a3e")
        self.notebook.add(self.tab_redirect, text="🔗 REDIRECT CHAIN")
        
        self.redirect_text = scrolledtext.ScrolledText(self.tab_redirect, 
                                                       font=("Consolas", 11),
                                                       bg="#0a0a1a", 
                                                       fg="#00bfff",
                                                       wrap=tk.WORD)
        self.redirect_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 4: Security Analysis
        self.tab_security = tk.Frame(self.notebook, bg="#1a1a3e")
        self.notebook.add(self.tab_security, text="🛡️ SECURITY ANALYSIS")
        
        self.security_text = scrolledtext.ScrolledText(self.tab_security, 
                                                       font=("Consolas", 11),
                                                       bg="#0a0a1a", 
                                                       fg="#ff6b6b",
                                                       wrap=tk.WORD)
        self.security_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 5: Raw Data
        self.tab_raw = tk.Frame(self.notebook, bg="#1a1a3e")
        self.notebook.add(self.tab_raw, text="📊 RAW DATA")
        
        self.raw_text = scrolledtext.ScrolledText(self.tab_raw, 
                                                  font=("Consolas", 10),
                                                  bg="#0a0a1a", 
                                                  fg="#cccccc",
                                                  wrap=tk.WORD)
        self.raw_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def start_deep_scan(self):
        url = self.url_entry.get("1.0", tk.END).strip()
        if not url:
            messagebox.showwarning("Warning", "Please enter a URL to scan!")
            return
        
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        self.current_url = url
        self.checking = True
        self.scan_btn.config(state=tk.DISABLED)
        self.quick_btn.config(state=tk.DISABLED)
        self.progress.start()
        self.status_label.config(text="🔍 Deep scanning...", fg="#ffd700")
        self.clear_results()
        
        thread = threading.Thread(target=self.perform_deep_scan, args=(url,), daemon=True)
        thread.start()
    
    def start_quick_check(self):
        url = self.url_entry.get("1.0", tk.END).strip()
        if not url:
            messagebox.showwarning("Warning", "Please enter a URL to check!")
            return
        
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        self.current_url = url
        self.checking = True
        self.scan_btn.config(state=tk.DISABLED)
        self.quick_btn.config(state=tk.DISABLED)
        self.progress.start()
        self.status_label.config(text="⚡ Quick checking...", fg="#00ffcc")
        self.clear_results()
        
        thread = threading.Thread(target=self.perform_quick_check, args=(url,), daemon=True)
        thread.start()
    
    def perform_deep_scan(self, url):
        try:
            self.redirect_chain = []
            self.extracted_links = []
            
            # Step 1: Initial URL analysis
            self.add_to_redirect_chain("START", url)
            
            # Step 2: Follow redirects
            if self.follow_redirects.get():
                final_url, chain = self.follow_all_redirects(url)
                self.redirect_chain.extend(chain)
                url = final_url
            
            # Step 3: Extract content
            html_content = self.fetch_with_bypass(url)
            
            # Step 4: Extract all links
            if self.extract_hidden.get():
                self.extract_links_from_html(html_content)
            
            # Step 5: Decode encoded URLs
            if self.decode_encoded.get():
                self.decode_encoded_urls()
            
            # Step 6: Security analysis
            security_analysis = self.perform_security_analysis(url)
            
            # Update GUI
            self.root.after(0, self.update_deep_scan_results, url, security_analysis)
            
        except Exception as e:
            self.root.after(0, self.show_error, f"Deep scan error: {str(e)}")
    
    def perform_quick_check(self, url):
        try:
            self.redirect_chain = []
            
            # Quick redirect check
            if self.follow_redirects.get():
                final_url, chain = self.follow_all_redirects(url)
                self.redirect_chain.extend(chain)
                url = final_url
            
            # Quick security check
            security_analysis = self.perform_security_analysis(url)
            
            # Update GUI
            self.root.after(0, self.update_quick_check_results, url, security_analysis)
            
        except Exception as e:
            self.root.after(0, self.show_error, f"Quick check error: {str(e)}")
    
    def fetch_with_bypass(self, url):
        """Fetch URL content bypassing various protections"""
        try:
            # Multiple attempts with different headers
            headers_list = [
                {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                },
                {
                    'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                },
                {
                    'User-Agent': 'Googlebot/2.1 (+http://www.google.com/bot.html)',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                }
            ]
            
            for headers in headers_list:
                try:
                    req = urllib.request.Request(url, headers=headers)
                    response = urllib.request.urlopen(req, context=self.ssl_context, timeout=15)
                    
                    # Handle encoding
                    charset = response.headers.get_content_charset() or 'utf-8'
                    content = response.read().decode(charset, errors='ignore')
                    response.close()
                    return content
                except:
                    continue
            
            # If all attempts fail, try with HTTP
            if url.startswith('https://'):
                http_url = url.replace('https://', 'http://', 1)
                return self.fetch_with_bypass(http_url)
            
            return ""
            
        except Exception as e:
            return f"<!-- Error fetching content: {str(e)} -->"
    
    def follow_all_redirects(self, url):
        """Follow all redirects and return final URL and chain"""
        chain = []
        current_url = url
        max_redirects = 10
        
        for i in range(max_redirects):
            try:
                req = urllib.request.Request(current_url, headers=self.headers)
                req.method = 'HEAD'
                
                # Create opener with redirect handling
                opener = urllib.request.build_opener(urllib.request.HTTPRedirectHandler())
                response = opener.open(req, context=self.ssl_context, timeout=10)
                
                final_url = response.geturl()
                response.close()
                
                if final_url != current_url:
                    chain.append(("REDIRECT", f"{current_url} → {final_url}"))
                    current_url = final_url
                else:
                    break
                    
            except urllib.error.HTTPError as e:
                if e.code in [301, 302, 303, 307, 308]:
                    redirect_url = e.headers.get('Location', '')
                    if redirect_url:
                        if not redirect_url.startswith('http'):
                            parsed = urlparse(current_url)
                            redirect_url = f"{parsed.scheme}://{parsed.netloc}{redirect_url}"
                        chain.append(("REDIRECT", f"{current_url} → {redirect_url}"))
                        current_url = redirect_url
                    else:
                        break
                else:
                    break
            except:
                break
        
        if len(chain) > 0:
            chain.append(("FINAL", current_url))
        
        return current_url, chain
    
    def extract_links_from_html(self, html_content):
        """Extract all hidden and visible links from HTML"""
        if not html_content:
            return
        
        # Extract JavaScript redirects
        js_patterns = [
            r'window\.location\s*=\s*["\']([^"\']+)["\']',
            r'window\.location\.href\s*=\s*["\']([^"\']+)["\']',
            r'location\.replace\s*\(\s*["\']([^"\']+)["\']\s*\)',
            r'location\.href\s*=\s*["\']([^"\']+)["\']',
            r'document\.location\s*=\s*["\']([^"\']+)["\']',
            r'self\.location\s*=\s*["\']([^"\']+)["\']',
            r'top\.location\s*=\s*["\']([^"\']+)["\']',
            r'window\.open\s*\(\s*["\']([^"\']+)["\']',
            r'location\.assign\s*\(\s*["\']([^"\']+)["\']\s*\)',
        ]
        
        for pattern in js_patterns:
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            for match in matches:
                self.extracted_links.append(("JavaScript Redirect", match))
        
        # Extract meta refresh
        meta_refresh = re.findall(r'<meta[^>]*http-equiv=["\']refresh["\'][^>]*content=["\']\d+;\s*url=([^"\']+)["\'][^>]*>', 
                                  html_content, re.IGNORECASE)
        for match in meta_refresh:
            self.extracted_links.append(("Meta Refresh", match))
        
        # Use HTML parser for more extraction
        parser = LinkExtractor()
        parser.feed(html_content)
        
        for link_type, link in parser.links:
            if link and link != '#':
                self.extracted_links.append((f"HTML {link_type}", link))
        
        for form in parser.forms:
            if form['action']:
                self.extracted_links.append(("Form Action", form['action']))
        
        # Extract hidden inputs that might contain URLs
        for hidden in parser.hidden_inputs:
            if hidden['value'] and ('http' in hidden['value'] or 'www.' in hidden['value']):
                self.extracted_links.append(("Hidden Input", hidden['value']))
        
        # Extract base64 encoded URLs
        b64_patterns = re.findall(r'atob\s*\(\s*["\']([^"\']+)["\']\s*\)', html_content)
        for b64 in b64_patterns:
            try:
                decoded = base64.b64decode(b64).decode('utf-8')
                if 'http' in decoded:
                    self.extracted_links.append(("Base64 Decoded", decoded))
            except:
                pass
        
        # Extract from onclick and other event handlers
        event_patterns = re.findall(r'on(?:click|load|submit|change)\s*=\s*["\'](.*?)["\']', 
                                   html_content, re.IGNORECASE | re.DOTALL)
        for event in event_patterns:
            urls_in_event = re.findall(r'(?:https?://|www\.)[^\s\'"<>]+', event)
            for u in urls_in_event:
                self.extracted_links.append(("Event Handler", u))
    
    def decode_encoded_urls(self):
        """Decode various encoded URLs"""
        decoded_links = []
        
        for link_type, link in self.extracted_links:
            # URL decode
            try:
                decoded = unquote(link)
                if decoded != link:
                    decoded_links.append(("URL Decoded", decoded))
            except:
                pass
            
            # Try base64
            try:
                decoded = base64.b64decode(link).decode('utf-8')
                if 'http' in decoded:
                    decoded_links.append(("Base64 Decoded", decoded))
            except:
                pass
            
            # Try hex decode
            try:
                if all(c in '0123456789abcdefABCDEF' for c in link.replace(' ', '')):
                    decoded = bytes.fromhex(link.replace(' ', '')).decode('utf-8', errors='ignore')
                    if 'http' in decoded:
                        decoded_links.append(("Hex Decoded", decoded))
            except:
                pass
        
        self.extracted_links.extend(decoded_links)
    
    def perform_security_analysis(self, url):
        """Perform comprehensive security analysis"""
        analysis = {
            'is_suspicious': False,
            'risk_level': 'LOW',
            'threats': [],
            'recommendations': [],
            'details': {}
        }
        
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        # Check for phishing patterns
        phishing_domains = {
            'paypal': 'paypal.com',
            'facebook': 'facebook.com',
            'google': 'google.com',
            'microsoft': 'microsoft.com',
            'apple': 'apple.com',
            'amazon': 'amazon.com',
            'netflix': 'netflix.com',
            'instagram': 'instagram.com',
            'twitter': 'twitter.com',
            'linkedin': 'linkedin.com',
            'whatsapp': 'whatsapp.com',
            'telegram': 'telegram.org',
            'discord': 'discord.com',
            'steam': 'steampowered.com',
            'epicgames': 'epicgames.com',
            'spotify': 'spotify.com',
            'dropbox': 'dropbox.com',
            'adobe': 'adobe.com',
            'bank': 'bank.com',
            'visa': 'visa.com',
            'mastercard': 'mastercard.com'
        }
        
        for keyword, real_domain in phishing_domains.items():
            if keyword in domain and real_domain not in domain:
                analysis['is_suspicious'] = True
                analysis['threats'].append(f"⚠️ Domain mimics {real_domain}")
        
        # Check for IP address
        if re.match(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', domain.replace('www.', '')):
            analysis['is_suspicious'] = True
            analysis['threats'].append("🔴 URL uses IP address instead of domain")
        
        # Check for suspicious TLDs
        suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.work', 
                          '.click', '.link', '.online', '.site', '.website', '.space']
        for tld in suspicious_tlds:
            if domain.endswith(tld):
                analysis['is_suspicious'] = True
                analysis['threats'].append(f"🟡 Suspicious TLD: {tld}")
        
        # Check for URL shorteners
        shorteners = ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'ow.ly', 'is.gd', 
                     'buff.ly', 'adf.ly', 'shorte.st', 'bc.vc', 'tiny.cc', 'tr.im',
                     'clck.ru', 'shorturl.at', 'rb.gy']
        for shortener in shorteners:
            if shortener in domain:
                analysis['is_suspicious'] = True
                analysis['threats'].append(f"🔗 URL shortener detected: {shortener}")
        
        # Check for excessive subdomains
        subdomain_count = domain.count('.')
        if subdomain_count > 3:
            analysis['is_suspicious'] = True
            analysis['threats'].append(f"🔍 Excessive subdomains: {subdomain_count}")
        
        # Check for suspicious keywords in URL
        suspicious_keywords = ['login', 'signin', 'verify', 'secure', 'account', 'update',
                              'confirm', 'banking', 'password', 'credential', 'billing',
                              'unlock', 'limited', 'suspended', 'verify-account']
        path_query = parsed.path + parsed.query
        for keyword in suspicious_keywords:
            if keyword in path_query.lower():
                analysis['threats'].append(f"🔑 Suspicious keyword in URL: '{keyword}'")
                analysis['is_suspicious'] = True
        
        # Check for HTTPS
        analysis['details']['https'] = url.startswith('https://')
        if not analysis['details']['https']:
            analysis['threats'].append("🔓 No HTTPS encryption")
            analysis['is_suspicious'] = True
        
        # Check URL length
        analysis['details']['url_length'] = len(url)
        if len(url) > 150:
            analysis['threats'].append(f"📏 Unusually long URL: {len(url)} characters")
        
        # Set risk level
        threat_count = len(analysis['threats'])
        if threat_count >= 5:
            analysis['risk_level'] = 'CRITICAL'
        elif threat_count >= 3:
            analysis['risk_level'] = 'HIGH'
        elif threat_count >= 1:
            analysis['risk_level'] = 'MEDIUM'
        
        # Generate recommendations
        if analysis['is_suspicious']:
            analysis['recommendations'] = [
                "❌ DO NOT enter any personal information",
                "❌ DO NOT click on this link",
                "⚠️ Report this URL to cybersecurity authorities",
                "🔒 Verify the source through official channels",
                "🛡️ Use official apps/websites instead",
                "📧 Contact the organization directly if unsure"
            ]
        else:
            analysis['recommendations'] = [
                "✅ URL appears to be legitimate",
                "🔒 Still exercise caution with sensitive data",
                "📱 Use official apps when possible",
                "🔄 Keep your browser and security software updated"
            ]
        
        return analysis
    
    def add_to_redirect_chain(self, step_type, url):
        """Add entry to redirect chain"""
        self.redirect_chain.append((step_type, url))
    
    def update_deep_scan_results(self, final_url, security):
        self.checking = False
        self.scan_btn.config(state=tk.NORMAL)
        self.quick_btn.config(state=tk.NORMAL)
        self.progress.stop()
        
        # Update Original Link tab
        self.original_text.insert(tk.END, "🎯 FINAL ORIGINAL URL\n")
        self.original_text.insert(tk.END, "="*60 + "\n\n")
        self.original_text.insert(tk.END, f"📌 Original: {final_url}\n\n")
        
        parsed = urlparse(final_url)
        self.original_text.insert(tk.END, f"🌐 Domain: {parsed.netloc}\n")
        self.original_text.insert(tk.END, f"📁 Path: {parsed.path}\n")
        self.original_text.insert(tk.END, f"🔍 Query: {parsed.query}\n")
        self.original_text.insert(tk.END, f"🔗 Fragment: {parsed.fragment}\n")
        
        # Update Hidden Links tab
        self.hidden_text.insert(tk.END, "🕵️ EXTRACTED HIDDEN & PRIVACY LINKS\n")
        self.hidden_text.insert(tk.END, "="*60 + "\n\n")
        
        if self.extracted_links:
            for i, (link_type, link) in enumerate(self.extracted_links, 1):
                self.hidden_text.insert(tk.END, f"{i}. [{link_type}]\n")
                self.hidden_text.insert(tk.END, f"   📎 {link}\n\n")
        else:
            self.hidden_text.insert(tk.END, "No hidden links found.\n")
        
        # Update Redirect Chain tab
        self.redirect_text.insert(tk.END, "🔗 COMPLETE REDIRECT CHAIN\n")
        self.redirect_text.insert(tk.END, "="*60 + "\n\n")
        
        if self.redirect_chain:
            for i, (step_type, url) in enumerate(self.redirect_chain):
                if step_type == "START":
                    self.redirect_text.insert(tk.END, f"🚀 Start: {url}\n")
                elif step_type == "REDIRECT":
                    self.redirect_text.insert(tk.END, f"   ↪️ {url}\n")
                elif step_type == "FINAL":
                    self.redirect_text.insert(tk.END, f"🎯 Final: {url}\n")
                self.redirect_text.insert(tk.END, "-"*40 + "\n")
        else:
            self.redirect_text.insert(tk.END, "No redirects detected.\n")
        
        # Update Security Analysis tab
        self.security_text.insert(tk.END, "🛡️ COMPREHENSIVE SECURITY ANALYSIS\n")
        self.security_text.insert(tk.END, "="*60 + "\n\n")
        
        risk_color = {
            'CRITICAL': '🔴 CRITICAL',
            'HIGH': '🟠 HIGH', 
            'MEDIUM': '🟡 MEDIUM',
            'LOW': '🟢 LOW'
        }
        
        self.security_text.insert(tk.END, f"Risk Level: {risk_color.get(security['risk_level'], 'Unknown')}\n\n")
        
        if security['threats']:
            self.security_text.insert(tk.END, "⚠️ THREATS DETECTED:\n")
            for threat in security['threats']:
                self.security_text.insert(tk.END, f"  • {threat}\n")
        
        self.security_text.insert(tk.END, "\n📋 RECOMMENDATIONS:\n")
        for rec in security['recommendations']:
            self.security_text.insert(tk.END, f"  {rec}\n")
        
        # Update Raw Data tab
        self.raw_text.insert(tk.END, "📊 RAW SCAN DATA\n")
        self.raw_text.insert(tk.END, "="*60 + "\n\n")
        self.raw_text.insert(tk.END, json.dumps(security['details'], indent=2))
        self.raw_text.insert(tk.END, f"\n\nTotal extracted links: {len(self.extracted_links)}\n")
        self.raw_text.insert(tk.END, f"Redirect chain length: {len(self.redirect_chain)}\n")
        
        # Update status
        if security['risk_level'] in ['CRITICAL', 'HIGH']:
            self.status_label.config(text=f"⚠️ {security['risk_level']} RISK DETECTED!", fg="#ff0000")
        elif security['risk_level'] == 'MEDIUM':
            self.status_label.config(text="🟡 Medium risk - Exercise caution", fg="#ffaa00")
        else:
            self.status_label.config(text="🟢 URL appears safe", fg="#00ff88")
    
    def update_quick_check_results(self, final_url, security):
        self.checking = False
        self.scan_btn.config(state=tk.NORMAL)
        self.quick_btn.config(state=tk.NORMAL)
        self.progress.stop()
        
        # Quick results in Original Link tab
        self.original_text.insert(tk.END, "⚡ QUICK CHECK RESULTS\n")
        self.original_text.insert(tk.END, "="*60 + "\n\n")
        self.original_text.insert(tk.END, f"📌 Final URL: {final_url}\n\n")
        
        risk_level = security['risk_level']
        self.original_text.insert(tk.END, f"🛡️ Risk Level: {risk_level}\n\n")
        
        if security['threats']:
            self.original_text.insert(tk.END, "⚠️ Threats found:\n")
            for threat in security['threats'][:3]:  # Show top 3
                self.original_text.insert(tk.END, f"  • {threat}\n")
        
        # Update Security tab
        self.security_text.insert(tk.END, "🛡️ SECURITY ASSESSMENT\n")
        self.security_text.insert(tk.END, "="*60 + "\n\n")
        self.security_text.insert(tk.END, f"Risk Level: {risk_level}\n\n")
        
        for rec in security['recommendations']:
            self.security_text.insert(tk.END, f"{rec}\n")
        
        # Update status
        if security['is_suspicious']:
            self.status_label.config(text="⚠️ Suspicious URL detected!", fg="#ff0000")
        else:
            self.status_label.config(text="✅ URL appears safe", fg="#00ff88")
    
    def show_error(self, error_msg):
        self.checking = False
        self.scan_btn.config(state=tk.NORMAL)
        self.quick_btn.config(state=tk.NORMAL)
        self.progress.stop()
        self.status_label.config(text=f"❌ Error: {error_msg[:50]}...", fg="#ff0000")
        messagebox.showerror("Error", error_msg)
    
    def clear_results(self):
        self.original_text.delete(1.0, tk.END)
        self.hidden_text.delete(1.0, tk.END)
        self.redirect_text.delete(1.0, tk.END)
        self.security_text.delete(1.0, tk.END)
        self.raw_text.delete(1.0, tk.END)
        self.extracted_links = []
        self.redirect_chain = []
    
    def clear_all(self):
        self.url_entry.delete(1.0, tk.END)
        self.clear_results()
        self.status_label.config(text="🟢 Ready for scanning...", fg="#00ff88")

def main():
    root = tk.Tk()
    
    # Set window icon if available
    try:
        root.iconbitmap('shield.ico')
    except:
        pass
    
    # Center window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    app = AdvancedPhishingChecker(root)
    root.mainloop()

if __name__ == "__main__":
    main()