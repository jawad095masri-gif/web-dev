// Initialize EmailJS
emailjs.init('YVD8uM5488M0iCDDq');

// Get the form element
const contactForm = document.getElementById('contactForm');

// Handle form submission
contactForm.addEventListener('submit', function(event) {
  event.preventDefault();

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
    alert('Thank you! Your message has been sent successfully.');
    contactForm.reset();
  }, function(error) {
    console.log('Failed to send email:', error);
    alert('Failed to send message. Please try again later.');
  });
});
