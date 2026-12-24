<img src="./orbit.svg" width="100%" alt="Kumud Ranjan · Full-stack developer · Noida, India">

<p align="center">
  <a href="#mission-control">Mission control</a>  ·
  <a href="#careconnect">CareConnect</a>  ·
  <a href="#engineering-log">Engineering log</a>  ·
  <a href="https://github.com/kumudkode?tab=repositories">All repositories ↗</a>
</p>

## Mission control

I'm **Kumud Ranjan**, an Associate Analyst at GlobalLogic building full-stack applications. I like projects that start with a messy input and end with a clear next step. In CareConnect, that input is a photo of a prescription.

I work mostly with **JavaScript, React and Next.js**. On the backend, I’m learning Spring Boot by building a user management system in Java.

## CareConnect

`01 / FEATURED MISSION`　 **AI-assisted patient care and medication management**

[Launch the demo ↗](https://careconnectweb.vercel.app) · [Explore the source ↗](https://github.com/kumudkode/CareConnect)

A prescription photo is easy to save and hard to use as a daily checklist. I built CareConnect for my MCA project to connect that photo to a medicine inventory, reminders and a dashboard.

**Choose a seat on the flight deck.**

<details>
<summary><b>01　Patient view</b>　·　Follow a prescription from upload to reminder</summary>

1. Upload a prescription image in JPG, PNG or WebP format.
2. Compare the extracted medicine details with the original in a review table.
3. Save the reviewed entries to the medicine inventory and set reminders.
4. Return to the dashboard to check medicines and view trends in recorded vitals.

For a demo, use fictional data. One detail worth checking is whether a blurry dosage is easy to spot before saving.

</details>

<details>
<summary><b>02　Clinician view</b>　·　See what changes with the role</summary>

The patient dashboard focuses on one person’s routine. The clinician dashboard opens with a roster and group statistics so a clinician can start with an overview and then look at an individual record.

The design question I keep coming back to is **what does each person need to see first?**

</details>

<details>
<summary><b>03　Engineering view</b>　·　Open the system map</summary>

| Component | What it does |
| --- | --- |
| Next.js App Router | Organizes the patient and clinician screens |
| Firebase Authentication | Handles email and password sign-in |
| Cloud Firestore and Storage | Store structured records and uploaded files |
| Recharts | Plots changes in recorded vitals |
| Groq | Powers Maya, the conversational assistant |

The key handoff is the **review table**. It gives the user a chance to compare extracted text with the source before it becomes part of their daily routine.

</details>

## Engineering log

| Signal | Project | What I’m working on |
| --- | --- | --- |
| `BUILDING` | User Management System | Java, Spring Boot and Maven. Following a request from the HTTP endpoint to the service layer. |
| `BUILT` | Shell Utility Toolkit | Linux shell utilities with automated tests and GitHub Actions. |
| `EXPLORING` | FDE Assistant | A prototype idea for tracing how an unfamiliar system works across onboarding guides and architecture documents. |

<details>
<summary><b>Decode a short transmission</b>　·　JavaScript challenge</summary>

What order will these messages arrive in?

```js
console.log("Launch");
setTimeout(() => console.log("Orbit"), 0);
Promise.resolve().then(() => console.log("Signal"));
console.log("Liftoff");
```

<details>
<summary>Reveal the flight log</summary>

**Launch → Liftoff → Signal → Orbit**

The two synchronous logs run first. The promise callback runs as a microtask before the browser picks up the timer task. A zero delay still leaves the timer waiting for its turn.

</details>
</details>

---

**Open channel**　 If you try CareConnect, I’d love to hear where you paused or had to guess what to do next. [Send project feedback ↗](https://github.com/kumudkode/CareConnect/issues)

<p align="center"><a href="#mission-control">↑ Return to mission control</a></p>
