// LapHub Cyber Edge Precision Core JavaScript

document.addEventListener('DOMContentLoaded', () => {
  // 1. Keyboard Shortcut: ⌘K or Ctrl+K to focus search input
  document.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      const searchInput = document.querySelector('input[type="text"][placeholder*="Search"]');
      if (searchInput) {
        searchInput.focus();
        searchInput.select();
      }
    }
  });

  // 2. Global AJAX Add to Cart Handler
  document.querySelectorAll('.ajax-add-cart').forEach(button => {
    button.addEventListener('click', function(e) {
      e.preventDefault();

      if (typeof window.IS_AUTHENTICATED !== 'undefined' && !window.IS_AUTHENTICATED) {
        if (typeof showToast === 'function') {
          showToast('Please sign in to add items to your cart.', 'error');
        }
        const currentUrl = window.location.pathname + window.location.search;
        setTimeout(() => {
          window.location.href = `/accounts/login/?next=${encodeURIComponent(currentUrl)}`;
        }, 800);
        return;
      }

      const laptopId = this.getAttribute('data-laptop-id');
      const specs = this.getAttribute('data-specs') || '';
      const csrfToken = getCookie('csrftoken');
      
      const formData = new FormData();
      formData.append('quantity', '1');
      formData.append('specs', specs);
      formData.append('ajax', '1');

      fetch(`/cart/add/${laptopId}/`, {
        method: 'POST',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'X-CSRFToken': csrfToken
        },
        body: formData
      })
      .then(res => {
        if (res.status === 401) {
          return res.json().then(data => {
            showToast(data.message || 'Please sign in to add items to your cart.', 'error');
            setTimeout(() => {
              window.location.href = data.redirect_url || '/accounts/login/';
            }, 800);
          });
        }
        return res.json();
      })
      .then(data => {
        if (!data) return;
        if (data.status === 'unauthenticated' || data.status === 'login_required') {
          showToast(data.message || 'Please sign in to add items to your cart.', 'error');
          setTimeout(() => {
            window.location.href = data.redirect_url || '/accounts/login/';
          }, 800);
          return;
        }
        if (data.status === 'success') {
          // Update cart badges in navbar
          document.querySelectorAll('.cart-badge-count').forEach(el => {
            el.innerText = data.cart_count;
            el.classList.remove('hidden');
          });
          showToast(data.message || 'Item added to hardware manifest!', 'success');
        } else if (data.status === 'error') {
          showToast(data.message || 'Product is currently unavailable.', 'error');
        }
      })
      .catch(err => {
        console.error('Cart add error:', err);
      });
    });
  });

  // 3. Global AJAX Wishlist Toggle Handler
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.ajax-toggle-wishlist');
    if (!btn) return;
    
    e.preventDefault();

    if (typeof window.IS_AUTHENTICATED !== 'undefined' && !window.IS_AUTHENTICATED) {
      if (typeof showToast === 'function') {
        showToast('Please sign in to save items to your wishlist.', 'error');
      }
      const currentUrl = window.location.pathname + window.location.search;
      setTimeout(() => {
        window.location.href = `/accounts/login/?next=${encodeURIComponent(currentUrl)}`;
      }, 800);
      return;
    }

    const laptopId = btn.getAttribute('data-laptop-id');
    const csrfToken = getCookie('csrftoken');
    
    fetch(`/catalog/wishlist/toggle/${laptopId}/`, {
      method: 'POST',
      headers: {
        'X-Requested-With': 'XMLHttpRequest',
        'X-CSRFToken': csrfToken
      }
    })
    .then(res => {
      if (res.status === 401) {
        return res.json().then(data => {
          showToast(data.message || 'Please sign in to save items to your wishlist.', 'error');
          setTimeout(() => {
            window.location.href = data.redirect_url || '/accounts/login/';
          }, 800);
        });
      }
      return res.json();
    })
    .then(data => {
      if (!data) return;
      if (data.status === 'unauthenticated' || data.status === 'login_required') {
        showToast(data.message || 'Please sign in to save items to your wishlist.', 'error');
        setTimeout(() => {
          window.location.href = data.redirect_url || '/accounts/login/';
        }, 800);
        return;
      }
      if (data.status === 'success') {
        // Update all wishlist badge counters in header and tabs
        document.querySelectorAll('.wishlist-badge-count').forEach(badge => {
          badge.textContent = data.count;
          if (data.count > 0) {
            badge.classList.remove('hidden');
          } else {
            badge.classList.add('hidden');
          }
        });

        // Update all buttons matching this laptop across the page
        document.querySelectorAll(`.ajax-toggle-wishlist[data-laptop-id="${data.laptop_id}"]`).forEach(b => {
          const icon = b.querySelector('.material-symbols-outlined') || b;
          if (data.action === 'added') {
            b.classList.add('text-status-danger');
            b.classList.remove('text-text-muted', 'text-text-secondary');
            if (icon) icon.style.fontVariationSettings = "'FILL' 1";
            b.title = 'Remove from Wishlist';
          } else {
            b.classList.remove('text-status-danger');
            b.classList.add('text-text-muted');
            if (icon) icon.style.fontVariationSettings = "'FILL' 0";
            b.title = 'Add to Wishlist';
          }
        });

        showToast(data.message, 'success');

        // If on the wishlist page, smoothly animate removal of the card
        const card = btn.closest('.wishlist-item-card');
        if (card && data.action === 'removed') {
          card.style.transition = 'all 0.3s ease';
          card.style.opacity = '0';
          card.style.transform = 'scale(0.9)';
          setTimeout(() => {
            card.remove();
            const remaining = document.querySelectorAll('.wishlist-item-card');
            if (remaining.length === 0) {
              window.location.reload();
            }
          }, 300);
        }
      } else if (data.status === 'error') {
        showToast(data.message || 'Product cannot be added to wishlist.', 'error');
      }
    })
    .catch(err => {
      console.error('Wishlist error:', err);
      showToast('Could not update wishlist', 'error');
    });
  });

  // Auto-dismiss alert messages after 4 seconds
  document.querySelectorAll('.toast-alert').forEach(alert => {
    setTimeout(() => {
      alert.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-10px)';
      setTimeout(() => alert.remove(), 500);
    }, 4000);
  });
});

// Toast notification helper
function showToast(message, type = 'success') {
  let toastContainer = document.getElementById('toast-container');
  if (!toastContainer) {
    toastContainer = document.createElement('div');
    toastContainer.id = 'toast-container';
    toastContainer.className = 'fixed bottom-6 right-6 z-50 flex flex-col gap-2 pointer-events-none';
    document.body.appendChild(toastContainer);
  }

  const toast = document.createElement('div');
  toast.className = `p-4 rounded-xl border backdrop-blur-md shadow-2xl flex items-center gap-3 font-label-md text-sm pointer-events-auto toast-alert ${
    type === 'success' 
      ? 'bg-surface-card/95 border-primary-container text-text-primary glow-cyan-sm' 
      : 'bg-surface-card/95 border-status-danger text-status-danger'
  }`;

  toast.innerHTML = `
    <span class="material-symbols-outlined text-primary-container">check_circle</span>
    <span>${message}</span>
  `;

  toastContainer.appendChild(toast);

  setTimeout(() => {
    toast.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(10px)';
    setTimeout(() => toast.remove(), 400);
  }, 3000);
}

// Helper to retrieve CSRF token
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

// Payment method switcher on checkout
function switchPayment(method) {
  const tabs = ['card', 'netbanking', 'upi', 'cod'];
  tabs.forEach(item => {
    const btn = document.getElementById('tab-' + item);
    const content = document.getElementById('content-' + item);
    
    if (btn && content) {
      if (item === method) {
        btn.className = "py-2.5 px-2 rounded-lg text-center font-label-md text-label-md transition-all border bg-primary-container/15 text-primary-container border-primary-container flex flex-col items-center gap-1 shadow-[0_0_12px_rgba(0,229,255,0.2)]";
        content.classList.remove('hidden');
      } else {
        btn.className = "py-2.5 px-2 rounded-lg text-center font-label-md text-label-md transition-all border border-border-subtle text-text-secondary hover:text-text-primary hover:bg-surface-card-hover/40 flex flex-col items-center gap-1";
        content.classList.add('hidden');
      }
    }
  });

  const methodInput = document.getElementById('payment-method-input');
  if (methodInput) {
    const labels = {
      'card': 'Credit / Debit',
      'netbanking': 'Net Banking',
      'upi': 'UPI / Wallet QR',
      'cod': 'Cash on Delivery'
    };
    methodInput.value = labels[method] || 'Credit / Debit';
  }
}

// Gallery thumbnail switcher on PDP
function switchGalleryImage(imgUrl, thumbEl) {
  const mainImg = document.getElementById('mainGalleryImg');
  if (mainImg) {
    mainImg.src = imgUrl;
  }
  document.querySelectorAll('.gallery-thumb').forEach(btn => {
    btn.classList.remove('border-primary-container', 'border-2');
    btn.classList.add('border-border-subtle');
  });
  if (thumbEl) {
    thumbEl.classList.remove('border-border-subtle');
    thumbEl.classList.add('border-primary-container', 'border-2');
  }
}
