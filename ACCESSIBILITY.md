# Accessibility

PiControl 01 should be easy to use for as many people as possible, including people with different vision, hearing, movement and learning needs.

This file explains the accessibility goals for the project. It is a guide for contributors, not a statement that PiControl 01 already meets a formal accessibility standard.

## Our goals

### Readable text

- Use clear, simple language.
- Use text that is large enough to read from the normal viewing distance.
- Keep good contrast between text and its background.
- Do not put important text over busy images or patterns.
- Avoid long messages that are cut off. Wrap text or provide a way to view the full message.
- Use clear names for buttons and settings.

### Clear controls

- Make buttons and touch controls large enough to tap comfortably.
- Leave enough space between controls to help prevent accidental taps.
- Use familiar, consistent icons.
- Give icons a text label or an accessible name where the interface supports it.
- Do not use colour alone to show an error, warning or selected state. Add text or another clear visual sign.
- Make it clear which control is selected or active.

### Keyboard and alternative input

- Where practical, allow important actions to be reached using a keyboard.
- Keep the focus order logical.
- Make the current keyboard focus visible.
- Do not make an action depend only on a mouse hover or a precise gesture.
- Consider users who use switches or other alternative input devices.

### Sound and visual feedback

- Do not communicate important information using sound alone. Show a visual message as well.
- Do not communicate important information using colour alone.
- Keep animations and flashing effects limited.
- Avoid rapid flashing.
- Make it possible to turn off optional animations or screensaver effects where practical.

### Simple and predictable design

- Use the same words and icons for the same actions throughout the app.
- Keep menus and settings organised in a predictable way.
- Explain errors in simple language and, where possible, tell the user how to fix them.
- Avoid time limits where they are not needed. Give users enough time to read messages and make choices.

## Guidance for contributors

When changing the user interface:

1. Follow the goals above.
2. Check text and controls at the actual screen size used by PiControl.
3. Check that text is not clipped, hidden or too small.
4. Check contrast in both normal and disabled states.
5. Test buttons and important actions with touch input.
6. Test keyboard input where the feature supports it.
7. Check that warnings and status changes are understandable without relying on colour or sound alone.
8. Mention any accessibility limitations in the pull request.

Do not claim that a change is accessible or compliant with WCAG unless it has been properly tested against the relevant requirements.

## Known limitations

PiControl 01 uses a Tkinter-based interface designed mainly for a Raspberry Pi touchscreen. Some assistive technologies, such as screen readers, may not be able to understand every custom-drawn control on the canvas.

Contributors should avoid making this limitation worse. Where possible, provide readable text, keyboard access, clear focus feedback and standard Tkinter controls with meaningful labels.

## Reporting an accessibility problem

If you find an accessibility problem, open a GitHub issue:

https://github.com/FabioFasel/PiControl-01/issues

Choose a clear title and explain:

- Which screen or feature has the problem.
- What makes it difficult to use.
- What you expected to happen.
- Your screen size and input method, if relevant.
- Steps to reproduce the problem.

Suggestions from people who use assistive technology are welcome.

## Further information

For general accessibility guidance, see the [Web Content Accessibility Guidelines (WCAG)](https://www.w3.org/WAI/standards-guidelines/wcag/). WCAG is a useful reference, but this document does not mean that PiControl 01 is WCAG compliant.
