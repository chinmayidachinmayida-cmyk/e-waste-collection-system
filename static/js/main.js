/**
 * main.js - Client-Side Logic for E-Waste Collection System
 * Provides mobile menu toggle, client-side form validation, copy-to-clipboard,
 * and admin status modal interactions.
 */

document.addEventListener('DOMContentLoaded', function () {
  // 1. Mobile Menu Toggle
  const mobileToggle = document.getElementById('mobileToggle');
  const navLinks = document.getElementById('navLinks');

  if (mobileToggle && navLinks) {
    mobileToggle.addEventListener('click', function () {
      navLinks.classList.toggle('active');
    });
  }

  // 2. Alert Dismissal
  const alertCloseButtons = document.querySelectorAll('.alert-close');
  alertCloseButtons.forEach(button => {
    button.addEventListener('click', function () {
      const alertBox = this.closest('.alert');
      if (alertBox) {
        alertBox.style.opacity = '0';
        setTimeout(() => alertBox.remove(), 250);
      }
    });
  });

  // 3. Copy Tracking ID to Clipboard
  const copyBtn = document.getElementById('copyTrackingBtn');
  if (copyBtn) {
    copyBtn.addEventListener('click', function () {
      const trackingCode = this.getAttribute('data-tracking') || document.getElementById('trackingIdDisplay')?.innerText;
      if (trackingCode) {
        navigator.clipboard.writeText(trackingCode.trim()).then(() => {
          const originalText = this.innerHTML;
          this.innerHTML = '<span>✓ Copied to Clipboard!</span>';
          this.style.backgroundColor = '#059669';
          this.style.color = '#ffffff';
          setTimeout(() => {
            this.innerHTML = originalText;
            this.style.backgroundColor = '';
            this.style.color = '';
          }, 2500);
        }).catch(err => {
          alert('Tracking ID: ' + trackingCode.trim());
        });
      }
    });
  }

  // 4. Pickup Request Client-Side Form Validation
  const pickupForm = document.getElementById('pickupForm');
  if (pickupForm) {
    // Restrict date input to today or future dates
    const dateInput = document.getElementById('pickup_date');
    if (dateInput) {
      const today = new Date().toISOString().split('T')[0];
      dateInput.setAttribute('min', today);
    }

    pickupForm.addEventListener('submit', function (e) {
      let isValid = true;
      const phoneInput = document.getElementById('phone');
      const qtyInput = document.getElementById('quantity');
      const pincodeInput = document.getElementById('pincode');

      // Clear previous error states
      pickupForm.querySelectorAll('.is-invalid').forEach(el => el.classList.remove('is-invalid'));

      // Validate Phone (10 digits)
      if (phoneInput) {
        const cleanPhone = phoneInput.value.replace(/[\s\-+]/g, '');
        if (!/^\d{10}$/.test(cleanPhone)) {
          phoneInput.classList.add('is-invalid');
          isValid = false;
        }
      }

      // Validate Pincode (4 to 8 digits)
      if (pincodeInput) {
        const pin = pincodeInput.value.trim();
        if (!/^\d{4,8}$/.test(pin)) {
          pincodeInput.classList.add('is-invalid');
          isValid = false;
        }
      }

      // Validate Quantity
      if (qtyInput) {
        const qty = parseInt(qtyInput.value, 10);
        if (isNaN(qty) || qty < 1) {
          qtyInput.classList.add('is-invalid');
          isValid = false;
        }
      }

      if (!isValid) {
        e.preventDefault();
        alert('Please correct the highlighted fields before submitting.');
      }
    });
  }

  // 5. Admin Status Update Modal
  const statusModal = document.getElementById('statusModal');
  const modalClose = document.getElementById('modalClose');
  const updateStatusForm = document.getElementById('updateStatusForm');
  const modalTrackingId = document.getElementById('modalTrackingId');
  const modalStatusSelect = document.getElementById('modalStatusSelect');
  const modalAdminNotes = document.getElementById('modalAdminNotes');

  // Open modal buttons
  const openModalBtns = document.querySelectorAll('.open-status-modal-btn');
  openModalBtns.forEach(btn => {
    btn.addEventListener('click', function () {
      const reqId = this.getAttribute('data-id');
      const tracking = this.getAttribute('data-tracking');
      const status = this.getAttribute('data-status');
      const notes = this.getAttribute('data-notes') || '';

      if (updateStatusForm) {
        updateStatusForm.action = `/admin/update-status/${reqId}`;
      }
      if (modalTrackingId) modalTrackingId.textContent = tracking;
      if (modalStatusSelect) modalStatusSelect.value = status;
      if (modalAdminNotes) modalAdminNotes.value = notes;

      if (statusModal) statusModal.classList.add('active');
    });
  });

  if (modalClose && statusModal) {
    modalClose.addEventListener('click', () => statusModal.classList.remove('active'));
    statusModal.addEventListener('click', (e) => {
      if (e.target === statusModal) statusModal.classList.remove('active');
    });
  }
});
