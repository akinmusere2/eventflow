// ==========================================================================
// EventFlow - Interactive UI & UX Enhancements
// ==========================================================================

document.addEventListener('DOMContentLoaded', () => {
    // 1. Initialize Bootstrap Tooltips
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    [...tooltipTriggerList].map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));

    // 2. Auto-dismiss flash alerts with smooth fade
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(() => {
                const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
                if (bsAlert) bsAlert.close();
            }, 400);
        }, 5500);
    });

    // 3. Confirm prompts for destructive actions
    const confirmButtons = document.querySelectorAll('[data-confirm]');
    confirmButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const message = btn.getAttribute('data-confirm') || 'Are you sure you want to proceed with this action?';
            if (!confirm(message)) {
                e.preventDefault();
                e.stopPropagation();
            }
        });
    });

    // 4. Password Visibility Toggle
    const togglePasswordBtns = document.querySelectorAll('.toggle-password-visibility');
    togglePasswordBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-target');
            const input = document.getElementById(targetId);
            const icon = btn.querySelector('i');
            if (input) {
                if (input.type === 'password') {
                    input.type = 'text';
                    if (icon) {
                        icon.classList.remove('bi-eye');
                        icon.classList.add('bi-eye-slash');
                    }
                } else {
                    input.type = 'password';
                    if (icon) {
                        icon.classList.remove('bi-eye-slash');
                        icon.classList.add('bi-eye');
                    }
                }
            }
        });
    });

    // 5. Dynamic Time Greeting on Dashboard
    const greetingEl = document.getElementById('dynamicGreeting');
    if (greetingEl) {
        const hour = new Date().getHours();
        let greeting = 'Good day';
        if (hour < 12) greeting = 'Good morning';
        else if (hour < 17) greeting = 'Good afternoon';
        else greeting = 'Good evening';
        greetingEl.textContent = greeting;
    }

    // 6. Dark / Light Mode Switcher with Persistence (Default: Dark Mode)
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeLabel = document.querySelector('.theme-toggle-label');

    function updateThemeUI(theme) {
        document.documentElement.setAttribute('data-bs-theme', theme);
        try {
            localStorage.setItem('eventflow-theme', theme);
        } catch (e) {
            // LocalStorage might be disabled in private browsing
        }
        if (themeLabel) {
            themeLabel.textContent = theme === 'dark' ? 'Dark' : 'Light';
        }
        if (themeToggleBtn) {
            themeToggleBtn.setAttribute('title', theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode');
        }
    }

    // Initialize UI state
    let activeTheme = document.documentElement.getAttribute('data-bs-theme') || 'dark';
    updateThemeUI(activeTheme);

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            activeTheme = document.documentElement.getAttribute('data-bs-theme') === 'dark' ? 'light' : 'dark';
            updateThemeUI(activeTheme);
        });
    }

    // 7. Universal Event Share Modal & Social Integration
    const shareModalEl = document.getElementById('eventShareModal');
    let shareModalInstance = null;
    if (shareModalEl && typeof bootstrap !== 'undefined') {
        shareModalInstance = new bootstrap.Modal(shareModalEl);
    }

    const shareInput = document.getElementById('shareModalLinkInput');
    const copyBtn = document.getElementById('btnCopyShareLink');
    const copyIcon = document.getElementById('copyIcon');
    const copyBtnText = document.getElementById('copyBtnText');
    const modalEventName = document.getElementById('shareModalEventName');
    const shareWhatsApp = document.getElementById('shareWhatsAppBtn');
    const shareTwitter = document.getElementById('shareTwitterBtn');
    const shareLinkedIn = document.getElementById('shareLinkedInBtn');
    const shareFacebook = document.getElementById('shareFacebookBtn');
    const shareTelegram = document.getElementById('shareTelegramBtn');
    const shareInstagram = document.getElementById('shareInstagramBtn');
    const instagramTip = document.getElementById('instagramTip');

    document.addEventListener('click', (e) => {
        const trigger = e.target.closest('[data-share-event]');
        if (!trigger) return;

        e.preventDefault();
        const eventTitle = trigger.getAttribute('data-event-title') || 'Nigerian Event on EventFlow';
        const eventUrl = trigger.getAttribute('data-event-url') || window.location.href;
        const fullUrl = eventUrl.startsWith('http') ? eventUrl : `${window.location.origin}${eventUrl}`;

        if (modalEventName) modalEventName.textContent = `Invite attendees to "${eventTitle}"`;
        if (shareInput) shareInput.value = fullUrl;

        // Reset copy button state & alerts
        if (copyBtnText) copyBtnText.textContent = 'Copy Link';
        if (copyIcon) copyIcon.className = 'bi bi-clipboard-check me-1';
        if (instagramTip) instagramTip.classList.add('d-none');

        // Prepare encoded social share texts
        const shareMsg = `Join us at "${eventTitle}"! Secure your attendee slot now on EventFlow:\n${fullUrl}`;
        const encodedMsg = encodeURIComponent(shareMsg);
        const encodedUrl = encodeURIComponent(fullUrl);
        const encodedTitle = encodeURIComponent(`Join us at "${eventTitle}"!`);

        // Update Social URLs
        if (shareWhatsApp) shareWhatsApp.href = `https://api.whatsapp.com/send?text=${encodedMsg}`;
        if (shareTwitter) shareTwitter.href = `https://twitter.com/intent/tweet?text=${encodedTitle}&url=${encodedUrl}`;
        if (shareLinkedIn) shareLinkedIn.href = `https://www.linkedin.com/sharing/share-offsite/?url=${encodedUrl}`;
        if (shareFacebook) shareFacebook.href = `https://www.facebook.com/sharer/sharer.php?u=${encodedUrl}`;
        if (shareTelegram) shareTelegram.href = `https://t.me/share/url?url=${encodedUrl}&text=${encodedTitle}`;

        // Native Web Share API if on mobile device supporting direct sharing
        if (navigator.share && window.innerWidth < 768 && trigger.hasAttribute('data-native-share')) {
            navigator.share({
                title: eventTitle,
                text: shareMsg,
                url: fullUrl
            }).catch(() => {
                if (shareModalInstance) shareModalInstance.show();
            });
        } else {
            if (shareModalInstance) shareModalInstance.show();
        }
    });

    // Copy to Clipboard logic
    function copyShareLinkToClipboard() {
        if (!shareInput) return;
        shareInput.select();
        shareInput.setSelectionRange(0, 99999);
        navigator.clipboard.writeText(shareInput.value).then(() => {
            if (copyBtnText) copyBtnText.textContent = 'Copied!';
            if (copyIcon) copyIcon.className = 'bi bi-check-lg me-1';
            setTimeout(() => {
                if (copyBtnText) copyBtnText.textContent = 'Copy Link';
                if (copyIcon) copyIcon.className = 'bi bi-clipboard-check me-1';
            }, 3000);
        }).catch(() => {
            document.execCommand('copy');
            if (copyBtnText) copyBtnText.textContent = 'Copied!';
        });
    }

    if (copyBtn) {
        copyBtn.addEventListener('click', copyShareLinkToClipboard);
    }

    if (shareInstagram) {
        shareInstagram.addEventListener('click', () => {
            copyShareLinkToClipboard();
            if (instagramTip) instagramTip.classList.remove('d-none');
            // Attempt to open instagram app or web
            setTimeout(() => {
                window.open('https://instagram.com', '_blank');
            }, 1000);
        });
    }
});
