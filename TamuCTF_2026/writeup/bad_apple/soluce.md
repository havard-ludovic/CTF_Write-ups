# [Bad-Apple] - Write-up

---
**Catégorie :** Web
**Link :** 

---

<br>

## Introduction
```
funny touhou reference

https://bad-apple.tamuctf.com
```

<br>

## Overview
The application's security relies on an Apache configuration and a Python Flask backend. The goal is to access a flag stored as a GIF in the admin user's directory, which is normally protected by Basic Authentication.


<br>

## Analysis

#### 1. Incomplete Apache Directive
The Apache configuration (httpd-append.conf) attempts to protect the /browse/admin/ directory, but the regex used is far too specific:

```
<FilesMatch "\.gif$">
    AuthType Basic
    AuthName "Restricted"
    AuthUserFile /etc/apache2/.htpasswd
    Require valid-user
</FilesMatch>
```

**The breach**: This only triggers authentication for files ending in ```.gif```. Any other extension, such as ```.png```, ```.txt```, or ```.mp4```, is served without any credential check, even if it resides in the admin folder.

2. Broken Access Control (IDOR)
In the Flask backend (wsgi_app.py), the user_id is retrieved directly from a cookie or a GET parameter without any session validation.

```Python
user_id = request.args.get('user_id')
```
or
```Python
request.cookies.get('user_id')
```

The application uses this user_id to build file paths. By knowing the administrator's folder name (admin), an unauthenticated user can force the server to process files belonging to the admin.

![browse](./images/browse.png)

![browse_admin](./images/browse_admin.png)

<br>

## Exploit Chain
The objective is to read ```e017b6321bda6812ec80e9fac368709e-flag.gif```. Since we cannot download it directly (Apache blocks .gif), we use the conversion logic as a side-channel.

<br>

#### Step 1: Indirect File Access
We trigger the ```/convert``` endpoint manually by supplying the admin's user_id and the flag's filename:

https://bad-apple.tamuctf.com/convert?user_id=admin&filename=e017b6321bda6812ec80e9fac368709e-flag.gif

<br>

#### Server Action:

The Python process (which has local filesystem access) reads the "protected" GIF.

```ffmpeg``` executes and converts the GIF into a series of PNG frames.

```Python
def extract_frames(input_path, output_dir, gif_name):
    os.makedirs(output_dir, exist_ok=True)
    
    width = 120
    
    cmd = [
        'ffmpeg', '-i', input_path,
        '-vf', f'fps=10,scale={width}:-1:flags=lanczos,palettegen',
        '-y', f'{output_dir}/palette.png'
    ]
    subprocess.run(cmd, capture_output=True)
    
    cmd = [
        'ffmpeg', '-i', input_path,
        '-i', f'{output_dir}/palette.png',
        '-lavfi', f'fps=10,scale={width}:-1:flags=lanczos[x];[x][1:v]paletteuse',
        '-y', f'{output_dir}/output.gif'
    ]
    subprocess.run(cmd, capture_output=True)
    
    frame_count = 0
    cmd = [
        'ffmpeg', '-i', f'{output_dir}/output.gif',
        f'{output_dir}/frame_%04d.png'
    ]
    subprocess.run(cmd, capture_output=True)
    
    for f in os.listdir(output_dir):
        if f.startswith('frame_') and f.endswith('.png'):
            frame_count += 1
```

The output is saved into ```/static/frames/admin/e017b632.../```.

<br>

#### Step 2: Bypassing Auth via Extension Change
Because the output files are now .png and stored in the ```/static/``` directory, the FilesMatch "\.gif$" directive no longer applies. We can access the frames directly through the browser without a password.

We see the flag by accessing:
https://bad-apple.tamuctf.com/static/frames/admin/e017b6321bda6812ec80e9fac368709e-flag/frame_0001.png

![flag](./images/flag.png)

:tada:

The flag is between frame_0001 and frame_0132. Check the frames in increments of 20.

<br>

## Flag
:triangular_flag_on_post:
gigem{3z_t0h0u_fl4g_r1t3}
:triangular_flag_on_post: