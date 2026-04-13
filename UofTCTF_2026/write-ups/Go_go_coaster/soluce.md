# [Go Go Coaster] - Write-up

---
**Catégorie :** OSINT
**Link :** https://github.com/UofTCTF/uoftctf-2026-chals-public/tree/main/go-go-coaster

---

<br>

## Introduction
<pre style="white-space: pre-wrap;"><code>
During an episode of Go Go Squid!, Han Shangyan was too scared to go on a roller coaster. What's the English name of this roller coaster? Also, what's its height in whole feet?

Flag format: uoftctf{Coaster_Name_HEIGHT}

Example: uoftctf{Yukon_Striker_999}

Notes:
Flag is case-insenstive, just remember to replace spaces with underscores and no decimal points
</code></pre>

<br>

## Overview
The goal of this OSINT challenge was to find the name of the roller coaster and its height in whole feet.

<br>

## Search Steps 

When we search for "Go Go Squid episode guide: Han Shangyan is too scared of roller coasters", the following page appears:
https://www.cpophome.com/go-go-squid-yang-zi-li-xian/recap/12/

If we search for this scene, we will find the following video:
https://www.youtube.com/watch?v=P1WTt3VLrJ8

When we research this attraction park, we will find that it is ```Happy Valley Shanghai```.

Next, search for "Happy Valley Shanghai roller coaster" and you will find the Wikipedia page :
https://fr.wikipedia.org/wiki/Diving_Coaster


We have the name of this roller coaster : ```Diving Coaster```
and the height in whole meter : ```65 m```

When we convert 65 meter to feet we have : ```213 ft```

:tada:

So the Flag is : :triangular_flag_on_post:uoftctf{Diving_Coaster_213}:triangular_flag_on_post: