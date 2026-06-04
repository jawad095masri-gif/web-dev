const loginTab = document.getElementById("loginTab");
const signupTab = document.getElementById("signupTab");

const loginForm = document.getElementById("loginForm");
const signupForm = document.getElementById("signupForm");
const formWrapper = document.querySelector(".form-wrapper");

// Switch to Login
loginTab.addEventListener("click", () => {
  if (loginForm.classList.contains("active")) return;

  formWrapper.classList.remove("slide-next");
  formWrapper.classList.add("slide-prev");

  loginTab.classList.add("active");
  signupTab.classList.remove("active");

  loginForm.classList.add("active");
  signupForm.classList.remove("active");
});

// Switch to Sign Up
signupTab.addEventListener("click", () => {
  if (signupForm.classList.contains("active")) return;

  formWrapper.classList.remove("slide-prev");
  formWrapper.classList.add("slide-next");

  signupTab.classList.add("active");
  loginTab.classList.remove("active");

  signupForm.classList.add("active");
  loginForm.classList.remove("active");
});

// Clear form inputs on submit
loginForm.addEventListener("submit", () => {
  setTimeout(() => {
    loginForm.reset();
    signupForm.reset();
  }, 100);
});

signupForm.addEventListener("submit", () => {
  setTimeout(() => {
    loginForm.reset();
    signupForm.reset();
  }, 100);
});