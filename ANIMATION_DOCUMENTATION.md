# Animated Form Transition Documentation

## Overview
This document explains the animated form transition added to the sign-in/sign-up component in the project. The animation creates a smooth sliding effect when the user switches between the Login and Sign Up forms.

## Files changed
- `css/signandlog.css`
- `javascript/singandlog.js`

## Goals
- Animate the form switch with a slide effect.
- Keep the animation smooth and visually clean.
- Preserve user interaction by enabling only the active form.

## CSS changes

### 1. `.form-wrapper`
The wrapper is the animation viewport.

```css
.form-wrapper {
  position: relative;
  min-height: 280px;
  overflow: hidden;
}
```

- `position: relative` allows absolutely positioned children to be placed inside it.
- `min-height: 280px` ensures the wrapper maintains height even when forms are hidden.
- `overflow: hidden` hides the parts of the forms that move outside the wrapper during animation.

### 2. `.form`
Each form is layered on top of the other and animated.

```css
.form {
  position: absolute;
  inset: 0;
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 16px;
  opacity: 0;
  pointer-events: none;
  transform: translateX(50px);
  transition: opacity 0.4s ease, transform 0.4s ease;
}
```

- `position: absolute` makes each form occupy the same area within the wrapper.
- `inset: 0` keeps the form pinned to all edges of the wrapper.
- `opacity: 0` hides inactive forms.
- `pointer-events: none` prevents interaction with inactive forms.
- `transform: translateX(50px)` shifts inactive forms slightly right.
- The transition property animates opacity and transform changes smoothly.

### 3. `.form.active`
Active forms become fully visible and centered.

```css
.form.active {
  opacity: 1;
  pointer-events: auto;
  transform: translateX(0);
}
```

- `opacity: 1` reveals the active form.
- `pointer-events: auto` allows the user to interact with the active form.
- `transform: translateX(0)` places the form in its normal position.

### 4. Slide direction classes
Two wrapper-level classes define the animation direction.

```css
.form-wrapper.slide-next .form:not(.active) {
  transform: translateX(-50px);
}
.form-wrapper.slide-prev .form:not(.active) {
  transform: translateX(50px);
}
```

- `slide-next` moves the hidden form left, which makes the new form appear from the right.
- `slide-prev` moves the hidden form right, which makes the new form appear from the left.
- These classes are toggled via JavaScript depending on which tab is clicked.

## JavaScript changes

The JavaScript update handles the tab click events and sets the animation direction.

### 1. Select form elements and wrapper

```js
const loginTab = document.getElementById("loginTab");
const signupTab = document.getElementById("signupTab");

const loginForm = document.getElementById("loginForm");
const signupForm = document.getElementById("signupForm");
const formWrapper = document.querySelector(".form-wrapper");
```

### 2. Login tab click behavior

```js
loginTab.addEventListener("click", () => {
  if (loginForm.classList.contains("active")) return;

  formWrapper.classList.remove("slide-next");
  formWrapper.classList.add("slide-prev");

  loginTab.classList.add("active");
  signupTab.classList.remove("active");

  loginForm.classList.add("active");
  signupForm.classList.remove("active");
});
```

- If the login form is already active, the click does nothing.
- `slide-prev` is added to make the animation move from left to right.
- The Login tab becomes active and the Login form is shown.

### 3. Sign Up tab click behavior

```js
signupTab.addEventListener("click", () => {
  if (signupForm.classList.contains("active")) return;

  formWrapper.classList.remove("slide-prev");
  formWrapper.classList.add("slide-next");

  signupTab.classList.add("active");
  loginTab.classList.remove("active");

  signupForm.classList.add("active");
  loginForm.classList.remove("active");
});
```

- If the signup form is already active, the click does nothing.
- `slide-next` is added to make the animation move from right to left.
- The Sign Up tab becomes active and the Sign Up form is shown.

## How the animation works

1. Both forms start positioned inside the same wrapper.
2. Inactive forms are hidden with `opacity: 0` and moved slightly off-center.
3. When a tab is clicked, the direction class is updated on the wrapper.
4. The active form receives `.active`, which moves it into place and fades it in.
5. The hidden form is moved out of view by the directional transform.

## Notes
- The visual effect is created by combining translation and opacity transitions.
- The wrapper-level direction classes (`slide-next`, `slide-prev`) control the flow.
- The code prevents unnecessary re-triggering by checking if the requested form is already active.

## Optional improvements
- Add a small `transition-delay` for the outgoing form to emphasize movement.
- Use a larger `translateX` value like `100px` for a more dramatic slide.
- Add an animated active tab indicator for a more polished segmented switch.
