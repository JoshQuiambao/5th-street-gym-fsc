# Putting the redesign on HighLevel (Control page)

These three files are the redesign split up for the HighLevel page builder.
The sign-up form is HighLevel's own **Form** element (the "New Years Special"
form), placed between the two code blocks, so the funnel counts opt-ins.

Don't edit these files by hand. Edit `index.html`, then rebuild them:

```
python3 tools/build_ghl.py
```

## Before you start

- Write down today's Control numbers, or plan to start a fresh split test, because
  stats from the old page and the new one will mix.
- Do it while traffic is low, or edit a cloned step first and swap it in when it looks right.

## Steps

1. **Header code.** Open the Control page's settings (gear icon), go to
   **Tracking Code > Header**, and paste all of `1-header-tracking-code.html`.
   Save.
2. **Clear the page.** Open the Control page in the editor (**Edit**) and
   delete the old sections.
3. **Top section.** Add a **full-width** section with no padding and no
   background, add one row and one column, and drop in a **Custom JS/HTML**
   element. Paste all of `2-custom-code-top.html`.
4. **Form section.** Add a section below it. Set the background to red
   `#D7261E` and the top and bottom padding to about 20-40px. Add a **Form**
   element and choose **New Years Special**. Width around 560px, centered.
5. **Bottom section.** Add another full-width section, no padding, no
   background, with a **Custom JS/HTML** element. Paste all of
   `3-custom-code-bottom.html`.
6. **Save, preview, publish.** Check it on a phone and a computer.
7. **Test.** Submit the form once with test details, then check that the
   Control's **Opt-ins** count goes up in the funnel step's Overview.

## Photos and videos

Inside HighLevel, file names like `01.jpg` or `media/sparring-01.mp4` don't
point anywhere, so they show as labeled placeholders. To fill them in:

1. Upload the file to HighLevel's **Media** library and copy its link.
2. In `index.html`, find the file name in the lists near the bottom
   (`CONFIG`, `REELS`, `GALLERY`, `PROGRAMS`, `COACHES`, `VOICES`) and
   replace it with the link.
3. Rebuild and re-paste `3-custom-code-bottom.html`.

The logo works the same way: replace `logo.png` in `index.html` with its
link, then rebuild and re-paste `2-custom-code-top.html`.

## If something looks off

- **The page isn't full width, or there are gaps between sections:** set those
  sections to full width with zero padding and margins.
- **The header or bottom buttons scroll away instead of staying put:** turn off
  any HighLevel entrance animation on those sections.
- **HighLevel won't save the header code because it's too long:** put the
  `<style>...</style>` part at the very top of the top Custom JS/HTML
  element instead.
