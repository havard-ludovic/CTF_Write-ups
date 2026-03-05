# [Baby web] - Write-up

---
**Catégorie :** Web
**Link :** https://github.com/ChallengeHackDay/hackday-2024-quals/tree/main/web/baby_web

---

<br>

## Introduction

Our mole has risked infiltrating the Syndicate but has managed to inform us that they have hidden a project within a web platform.

You need to connect to the instance and retrieve the secret project via the platform.

<br>

## Overview

The goal of this web challenge was to bypass access controls on a hidden administrative page. The exploitation process involved two main phases:

**Source Code Analysis**: Discovering a hidden endpoint, /SuperSecretProject, by inspecting the client-side HTML code (F12).

**Identity Spoofing**: Crafting a custom USER cookie to match the required "DS Bandit" identity.

**Header Manipulation**: Bypassing a user agent restriction rules by using Burp Suite to spoof the User-Agent string to DS-Mobile, granting access to the sensitive project data.

<br>

## Recon
When we open the website, we arrive at a page where there is just a text telling us that the site is under construction.

We begin by inspecting the client-side HTML code (F12) and see a comment telling us that there is a page called "**/SuperSecretProject**"

![first_page](./image/page1.png)

<br>
So let's go to this web page. We are being told that access is denied because we are not the user "DS Bandit".

![second_page](./image/page2.png)

<br>

## Exploitation

The error message explicitly mentioned a specific user. We intercept the request with Burp Suite and modify it with the Burp Repeater.
After few attempts, we found that we need to set "**USER=DS%20Bandit**" in the cookies.

![burp_page1](./image/burp1.png)

Upon sending the request with the correct cookie, a new error message appeared:

"_You need to be connecting from the DS Mobile_"

This confirmed that the server was also validating the User-Agent string.

So we change the user agent to "**DS Mobile**".
With both the identity (Cookie) and the environment (User-Agent) spoofed, the server finally validated the request. :tada:

![burp_page2](./image/burp2.png)


:triangular_flag_on_post: We obtained the flag "**HACKDAY{WEB101}**". :triangular_flag_on_post: