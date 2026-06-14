// Get the form element
const contactForm = document.getElementById('contactForm');
const toast = document.getElementById('toast');

// Initialize EmailJS (guarded in case the CDN script failed to load)
if (typeof emailjs !== 'undefined') {
  emailjs.init('YVD8uM5488M0iCDDq');
}

let toastTimeout;

// Show a temporary toast notification
function showToast(message, type) {
  const icon = type === 'success' ? 'fa-solid fa-circle-check' : 'fa-solid fa-circle-exclamation';
  toast.innerHTML = `<i class="${icon}"></i><span>${message}</span>`;
  toast.className = `toast show ${type}`;

  clearTimeout(toastTimeout);
  toastTimeout = setTimeout(() => {
    toast.classList.remove('show');
  }, 5000);
}

// Handle form submission
contactForm.addEventListener('submit', function(event) {
  event.preventDefault();

  if (typeof emailjs === 'undefined') {
    console.log('EmailJS failed to load.');
    showToast('Unable to send your message right now. Please try again later.', 'error');
    return;
  }

  // Get form values
  const userName = document.getElementById('user_name').value;
  const userEmail = document.getElementById('user_email').value;
  const userPhone = document.getElementById('user_phone').value;
  const message = document.getElementById('message').value;

  // Prepare template parameters
  const templateParams = {
    user_name: userName,
    user_email: userEmail,
    user_phone: userPhone,
    message: message
  };

  // Send email
  emailjs.send(
    'service_m0nsb0p',      // EmailJS service ID
    'service_0fnmoml',     // EmailJS template ID
    templateParams
  ).then(function(response) {
    console.log('Email sent successfully!', response.status, response.text);
    showToast("Thank you for contacting us! We've received your message and will get back to you shortly.", 'success');
    contactForm.reset();
  }, function(error) {
    console.log('Failed to send email:', error);
    showToast('Something went wrong while sending your message. Please try again later.', 'error');
  });
});
