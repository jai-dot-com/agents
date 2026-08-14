# Claymorphism Lock — "Secure Snap" Onboarding Animation

A self-contained Lottie/Bodymovin JSON animation of a claymorphism-style
padlock that snaps shut and confirms with a checkmark + glow pulse. Built for
an onboarding flow moment like *"your data is secure"* / *"we protect your
account"*.

![open](previews/01-open.png) ![snap](previews/02-snap-impact.png) ![secure](previews/03-secure-confirmed.png) ![idle](previews/04-idle-hold.png)

## Files

- `claymorphism-lock-secure-snap.json` — the animation, ready to drop into any
  Lottie player. Pure vector shapes (no images/fonts), ~16KB.
- `generate_lottie.py` — the Python script that generates the JSON. Edit the
  constants at the top (palette, timing, sizes) and re-run
  `python3 generate_lottie.py` to regenerate rather than hand-editing the
  JSON.
- `previews/` — static PNG stills of key frames (see table below) for quick
  reference without needing to render the animation.

## Spec

| | |
|---|---|
| Composition size | 512×512 (vector, scales to any size) |
| Frame rate | 60 fps |
| Duration | 150 frames / 2.5s |
| Background | transparent — designed to sit on a light surface (`#EEF1FA`-ish) |
| Loop | plays once by default; frames 90–150 are a gentle ambient glow pulse safe to loop if you want the "secured" state to keep breathing while the user reads onboarding copy |

## Story beats / markers

The JSON includes Lottie `markers` at each beat so host apps can key UI text
or haptics off them:

| Frame | Time | Beat |
|---|---|---|
| 0 | 0.00s | Lock pops/fades in |
| 0–14 | 0.00–0.23s | Intro pop-in (scale 80%→100%, fade in) |
| 14 | 0.23s | Shackle held open (anticipation beat — reads as "unsecured") |
| 14–34 | 0.23–0.57s | **Snap**: shackle slams shut with a fast ease + slight overshoot |
| 34 | 0.57s | Impact: body squash/stretch, ground shadow pulses, sparkle burst |
| 34–46 | 0.57–0.77s | Settle wobble |
| 40–64 | 0.67–1.07s | Success checkmark badge pops in with an elastic bounce |
| 36–70 | 0.60–1.17s | Glow ring expands out from the lock and fades ("secure" cue) |
| 100–140 | 1.67–2.33s | Second, softer glow pulse — ambient "actively protected" loop tail |

## Palette (claymorphism — soft pastel, glossy, puffy)

| Role | Colors |
|---|---|
| Lock body | gradient `#9DB0FA` → `#5C6EE0` (indigo/periwinkle) |
| Clay highlight (glossy bump, top-left) | white radial fade, ~55% → 0% opacity |
| Clay inner shadow (pressed look, bottom-right) | `#1C2461` radial fade, ~35% → 0% opacity |
| Shackle | gradient `#E3E8FD` → `#8592DE` |
| Keyhole | `#232B60` with `#5060C4` rim highlight |
| Success badge | gradient `#7CF2C0` → `#22C08A` (mint) with white checkmark |
| Glow ring / sparkles | `#5DE0B8` mint-teal, `#FFE27A` gold accents |
| Ground shadow | `#1B2050` radial fade |

All fills/strokes use gradients + layered soft shapes (no blur filters), so
the clay look renders identically everywhere — no dependency on effects
support in the target renderer.

## Integration

**Web (`lottie-web`):**
```js
import lottie from "lottie-web";
lottie.loadAnimation({
  container: document.getElementById("lock"),
  renderer: "svg",
  loop: false,
  autoplay: true,
  path: "/assets/lottie/claymorphism-lock-secure-snap.json",
});
```

**React (`lottie-react`):**
```jsx
import Lottie from "lottie-react";
import lockAnim from "./claymorphism-lock-secure-snap.json";

<Lottie animationData={lockAnim} loop={false} />
```

**React Native (`lottie-react-native`):**
```jsx
import LottieView from "lottie-react-native";

<LottieView
  source={require("./claymorphism-lock-secure-snap.json")}
  autoPlay
  loop={false}
/>
```

**iOS (`lottie-ios`):**
```swift
let animationView = LottieAnimationView(name: "claymorphism-lock-secure-snap")
animationView.play()
```

**Android (`com.airbnb.android:lottie`):**
```xml
<com.airbnb.lottie.LottieAnimationView
    android:layout_width="200dp"
    android:layout_height="200dp"
    app:lottie_rawRes="@raw/claymorphism_lock_secure_snap"
    app:lottie_autoPlay="true"
    app:lottie_loop="false" />
```

**Flutter (`lottie` package):**
```dart
Lottie.asset('assets/lottie/claymorphism-lock-secure-snap.json', repeat: false)
```

## Customizing

Because this is hand-generated (not exported from After Effects), it's easy
to tweak programmatically:

- **Recolor**: change the hex constants near the top of `generate_lottie.py`
  (`BODY_LIGHT`, `BODY_DARK`, `MINT_LIGHT`, etc.) to match your brand, then
  re-run the script.
- **Retime the snap**: adjust the frame numbers in `shackle_ks` (search for
  `"Shackle"`) — the snap is frames 14→34, overshoot settles by frame 46.
- **Loop the "secured" idle state**: many players accept an in/out point —
  point your player at frames 90–150 (`ip: 90, op: 150` equivalent) after
  the initial snap plays once, for a screen the user lingers on.
- **Resize**: it's fully vector; change `w`/`h` in the JSON (or `W`/`H` in
  the script) and everything scales proportionally.

No raster images, embedded fonts, or expressions are used, so the file is
lightweight and safe for all standard Lottie renderers (`lottie-web`,
`lottie-ios`, `lottie-android`, `lottie-react-native`, `rlottie`,
`dotlottie` players).
