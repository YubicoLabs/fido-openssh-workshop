# OpenSSH + FIDO workshop: follow-along guide

This page goes with the live workshop. It has every lab command from the slides, in the same order, so you can copy instead of typing. When a slide says **LAB 2 · STEP 4**, find "Lab 2, step 4" on this page.

- Use the copy button at the top right of each command box.
- Text in angle brackets, like `<username>`, is a placeholder. Put your own value there, without the brackets.
- Your output can look a little different from the examples. That is fine.
- Stuck? Ask Alan or Dennis.

**You need:** a terminal, Git, a browser, a FIDO2 security key and a personal GitHub account.

**Slides:** [OpenSourceSummitJapan2026.pdf](OpenSourceSummitJapan2026.pdf). Copy commands from this page, not from the PDF. Copying from the PDF changes some characters.

**Jump to:** [Before the workshop](#before-the-workshop) · [Setup check](#setup-check) · [Lab 1](#lab-1-your-key) · [Lab 2](#lab-2-signing) · [Lab 3](#lab-3-lose-the-laptop) · [Lab 4](#lab-4-attestation) · [After the workshop](#after-the-workshop)

## Before the workshop

About 10 minutes of setup. Do this before you come, if you can.

**Everyone**

- A laptop with a free USB port. A personal laptop is easiest, because some work laptops block installs.
- A personal GitHub account. Not a company account with single sign-on. Create one at <https://github.com/signup>. GitLab works too, but the steps on this page show GitHub.
- OpenSSH 8.4 or newer and Git 2.34 or newer.
- A FIDO2 security key, from any vendor. We hand out security keys at the session. If you bring your own, know its PIN if it has one.

**Linux**

Install the tool that sets a PIN on the security key:

```sh
sudo apt install fido2-tools
```

On Fedora, use `sudo dnf install fido2-tools`.

**macOS**

The OpenSSH that comes with macOS does not support security keys. Install the one from [Homebrew](https://brew.sh), then open a new terminal:

```sh
brew install openssh
```

**Windows 11**

Nothing to install. Use PowerShell or Windows Terminal, not Git Bash. WSL2 can work too, but set it up before you come: see "Using WSL2?" in the setup check below. In the session we show PowerShell.

If you install Git for Windows now, choose **Use external OpenSSH** in the installer. On Windows 10 the built-in OpenSSH is too old: install the latest from <https://github.com/PowerShell/Win32-OpenSSH/releases>, or plan to follow on the screen.

Then run the setup check below.

## Setup check

Run these before we start. The first two are for everyone.

```sh
ssh -V
```

You need OpenSSH 8.4 or newer. On Windows, 8.9 or newer.

```sh
git --version
```

You need Git 2.34 or newer.

Then the check for your system.

**Linux**

```sh
which fido2-token
```

You should see a path. You need this tool in Lab 1, step 2. If not, install it: `sudo apt install fido2-tools` or `sudo dnf install fido2-tools`.

**macOS**

```sh
which ssh-keygen
```

You should see a Homebrew path, not `/usr/bin`. If you see `/usr/bin`, run `brew install openssh` and open a new terminal. The OpenSSH that comes with macOS is built without support for security keys. Homebrew's openssh also brings `fido2-token`, which you need in Lab 1, step 2.

**Windows**

Look at your `ssh -V` line again. It should start with `OpenSSH_for_Windows`.

If it shows something else, you are in Git Bash or WSL, or another OpenSSH comes first on your PATH. Use PowerShell. Git Bash has its own OpenSSH, which cannot use security keys, and WSL cannot reach a USB security key by itself.

<details>
<summary>Using WSL2?</summary>

We show PowerShell in the session, but WSL2 works too. Set it up once, then follow the Linux commands on this page.

**Set up, once**

1. In PowerShell, check the OpenSSH that comes with Windows. `ssh -V` should start with `OpenSSH_for_Windows` and show 8.9 or newer.
2. In WSL, point ssh at the Windows helper, then open a new shell:

   ```sh
   echo 'export SSH_SK_HELPER="/mnt/c/Windows/System32/OpenSSH/ssh-sk-helper.exe"' >> ~/.bashrc
   ```

3. Work in your Linux home, not under `/mnt/c`. Run `cd ~` before you create the `fido-lab` folder. Under `/mnt/c`, ssh refuses the key file with "UNPROTECTED PRIVATE KEY FILE".

**What is different from Linux**

- Lab 1, step 2 (set a PIN): skip it. `fido2-token` cannot see the security key from WSL. Windows asks you to create a PIN in step 3.
- PIN and touch: the PIN always goes in a Windows window, never in the terminal.
- "Overwrite key in token?": answer `y`. It is a known bug and nothing is overwritten. If you run the create command twice, you get two keys on the security key.
- Lab 2, signing a commit: the terminal asks "Enter PIN" first. Press Enter, then type the PIN in the Windows window.
- Lab 2, push: use the macOS and Linux `core.sshCommand` line, not the Windows one.
- Lab 3, `ssh-keygen -K`: open Windows Terminal as administrator, then start WSL from there. The restored file name ends in a long ID.

More detail is in [Securing SSH and Git with FIDO2 on WSL2](https://developers.yubico.com/SSH/Securing_SSH_and_git_with_FIDO2_on_WSL2.html).

</details>

---

## Lab 1: Your key

Create one key on your security key and sign in to GitHub with it. You use this key in Labs 1 to 3.

### Lab 1, step 1: Get ready

```sh
mkdir fido-lab
cd fido-lab
```

No output. On Windows, PowerShell prints a short folder listing. That is fine.

Now plug in your security key.

### Lab 1, step 2: Set a PIN on the key

Your security key needs a PIN. Skip this step if it already has one.

> **Windows:** skip this step. Windows asks you to create a PIN in step 3.

**macOS and Linux:** two commands. First, list your key:

```sh
fido2-token -L
```

You should see something like this:

```text
/dev/hidraw0: vendor=0x…, product=0x… (name of your key)
```

The part before the colon is the device path. Copy only that part, not the rest of the line. On Linux it looks like `/dev/hidraw0`. On a Mac it looks like `ioreg://4295145126`. Use it in place of `<device>`:

```sh
fido2-token -S <device>
```

```text
Enter new PIN for /dev/hidraw0:
Enter the same PIN again:
```

Use 6 or more characters. Nothing shows while you type, and there is no message at the end. No message means it worked. 8 wrong tries lock the key.

<details>
<summary>Not what you see?</summary>

- `FIDO_ERR_INTERNAL`? The device path is old. It changes when you unplug the key and plug it in again, on a Mac every time. Run `fido2-token -L` again and use the new path.
- No `fido2-token` on Linux? Install it: `sudo apt install fido2-tools` or `sudo dnf install fido2-tools`. If apt cannot find the package, run `sudo apt update` first.
- No `fido2-token` on macOS? It comes with `brew install openssh`.
- You can also set the PIN in Chrome on macOS or Linux: open `chrome://settings/securityKeys`, then **Create a PIN**. Not in Safari or Firefox: they cannot set a PIN on a new key.
- Or use the app from the maker of your key.

</details>

### Lab 1, step 3: Create your key

One command, on one line. Type your PIN when asked, then touch the key when it blinks.

Linux, macOS and WSL:

```sh
ssh-keygen -t ed25519-sk -O resident -O verify-required -O application=ssh:lab -N '' -f ./id_ed25519_sk
```

Windows PowerShell. The same command, with `-N '""'` in place of `-N ''`:

```powershell
ssh-keygen -t ed25519-sk -O resident -O verify-required -O application=ssh:lab -N '""' -f ./id_ed25519_sk
```

In PowerShell 7, use the Linux and macOS command.

You should see something like this:

```text
Enter PIN for authenticator:
Your identification has been saved in ./id_ed25519_sk
```

> **Windows:** a Windows Security window asks for your PIN. If your key has no PIN yet, you create it there. You touch the key twice. The terminal also asks "Overwrite key in token (y/n)?". That question is a known bug in OpenSSH for Windows, and nothing is overwritten: answer `y`. The window says "passkey": that is your SSH key. Do not click **Change**.

What the parts mean:

- `-t ed25519-sk`: the key type. "sk" means security key.
- `-O resident`: also keep the handle on the security key. You need this in Lab 3.
- `-O verify-required`: ask for the PIN on every use.
- `-O application=ssh:lab`: a name, so today's key stays apart from your own keys.
- `-N ''`: no passphrase on the key file. The file is only a handle.
- `-f ./id_ed25519_sk`: the file name.

<details>
<summary>Not what you see?</summary>

- Asked for a passphrase? Press Enter twice. This is not your PIN.
- "Too many arguments"? You are in Windows PowerShell. Use the Windows command, with `-N '""'`.
- macOS or Linux, and not asked for a PIN? Your security key has no PIN. Do step 2, then run this command again.
- "Overwrite key in token"? Answer `y`. On Windows this question appears every time, because of a known bug. If you answer `n` there, you get a "bad permissions" error: run the command again and answer `y`.
- "invalid format"? Check that the key has a PIN (step 2). If it has, use `-t ecdsa-sk` in place of `-t ed25519-sk`.
- "feature not supported"? Use `-t ecdsa-sk` in place of `-t ed25519-sk`.
- Option not accepted? Your OpenSSH is older than 8.4. Tell Alan or Dennis.
- Windows, and not asked to create a PIN? Open **Settings**, **Accounts**, **Sign-in options**, **Security key**, **Manage**, then **Add**. Do not press **Reset**: it erases every passkey on the key.

</details>

### Lab 1, step 4: Copy the public key

```sh
cat ./id_ed25519_sk.pub
```

You should see one long line:

```text
sk-ssh-ed25519@openssh.com AAAAGnNrLXNzaC1lZDI1NTE5QG9wZW5zc2guY29tAAAAI… you@laptop
```

Copy the whole line, with no line breaks. The other file, `id_ed25519_sk` without `.pub`, stays on your laptop.

### Lab 1, step 5: Add it to GitHub

Use a personal GitHub account.

1. Open <https://github.com/settings/keys> and click **New SSH key**.
2. Title: `Workshop key`. Key type: `Authentication Key`.
3. Paste the line into **Key** and click **Add SSH key**.

GitHub may ask you to confirm with your password or a passkey. That is normal.

<details>
<summary>Not what you see?</summary>

- Key rejected? Copy the whole `.pub` line again, with no line breaks.

</details>

### Lab 1, step 6: Sign in

Type your PIN when asked, then touch the key.

```sh
ssh -T -o IdentitiesOnly=yes -i ./id_ed25519_sk git@github.com
```

> **Windows:** the PIN goes in the Windows Security window. If the terminal also asks for a PIN, press Enter.

First time connecting to GitHub from this laptop? ssh asks if you trust the server. Compare the fingerprint, then type `yes`:

```text
SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU (ED25519)
```

You should see something like this:

```text
Enter PIN for ED25519-SK key ./id_ed25519_sk:
Confirm user presence for key ED25519-SK SHA256:…
User presence confirmed
Hi <username>! You've successfully authenticated, but GitHub does not provide shell access.
```

<details>
<summary>Not what you see?</summary>

- No PIN and no touch? ssh used another key. Check that you typed `-o IdentitiesOnly=yes`.
- Permission denied? Go back to step 5. The key must be an Authentication Key.
- "invalid format" after the PIN? Your security key has no PIN. Go back to step 2, then do step 3 again.
- No reply at all? Port 22 is blocked. Use this:

  ```sh
  ssh -T -p 443 -o IdentitiesOnly=yes -i ./id_ed25519_sk git@ssh.github.com
  ```

</details>

The file on your laptop is only a handle. The private key never left your security key.

---

## Lab 2: Signing

Sign a Git commit with the same key, then see "Verified" on GitHub.

### Lab 2, step 1: Set up signing in Git

```sh
git init -b main demo
cd demo
git config gpg.format ssh
git config user.signingkey ../id_ed25519_sk
```

You should see:

```text
Initialized empty Git repository in …/fido-lab/demo/.git/
```

The two `git config` lines print nothing. They apply to this repository only.

### Lab 2, step 2: Make a signed commit

Use an email address that is verified on your GitHub account.

```sh
git config user.email "<your GitHub email>"
```

```sh
echo "hello" > README.md
git add README.md
git commit -S -m "My first signed commit"
```

Type your PIN. After the PIN, Git prints no message: the key blinks and waits. Touch it.

> **Windows:** press Enter at "Enter PIN" in the terminal. Then type the PIN in the Windows Security window.

```text
Enter PIN for ED25519-SK key:
[main (root-commit) 1a2b3c4] My first signed commit
```

<details>
<summary>Not what you see?</summary>

- "Please tell me who you are"? Also run `git config user.name "Your Name"`.
- Windows, and the commit fails with an error about signing or the key? Point Git at the `ssh-keygen` that comes with Windows, then commit again:

  ```powershell
  git config gpg.ssh.program "C:/Windows/System32/OpenSSH/ssh-keygen.exe"
  ```

- You keep your email private on GitHub? Use the `noreply` address shown at <https://github.com/settings/emails>.

</details>

### Lab 2, step 3: Prepare GitHub

Three things, in the same GitHub account as before.

1. Copy your public key again. You are in the `demo` folder now, so the file is one level up:

   ```sh
   cat ../id_ed25519_sk.pub
   ```

2. Open <https://github.com/settings/keys> and click **New SSH key**. Title: `Workshop key`. Key type: `Signing Key`. Paste the line and click **Add SSH key**.
3. Open <https://github.com/new>. Repository name: `fido-lab-demo`. Do not add a README. Click **Create repository**.

Why add the key again? GitHub keeps two lists. An Authentication Key lets you sign in and push. Only a Signing Key makes a commit show "Verified".

### Lab 2, step 4: Push to GitHub

Put your GitHub user name in place of `<username>`.

```sh
git remote add origin git@github.com:<username>/fido-lab-demo.git
```

macOS and Linux:

```sh
git config core.sshCommand "ssh -o IdentitiesOnly=yes -i ../id_ed25519_sk"
```

Windows. Git for Windows has its own ssh, and it cannot use security keys. This line points Git at the ssh that comes with Windows:

```powershell
git config core.sshCommand "C:/Windows/System32/OpenSSH/ssh.exe -o IdentitiesOnly=yes -i ../id_ed25519_sk"
```

Then, on every system:

```sh
git push -u origin main
```

Type your PIN, then touch the key.

> **Windows:** the PIN goes in the Windows Security window. If the terminal also asks for a PIN, press Enter.

```text
Enter PIN for ED25519-SK key ../id_ed25519_sk:
To github.com:<username>/fido-lab-demo.git
 * [new branch]      main -> main
```

<details>
<summary>Not what you see?</summary>

- Push rejected? The repository on GitHub must be empty, with no README.
- Permission denied? The key must be an Authentication Key ([Lab 1, step 5](#lab-1-step-5-add-it-to-github)).
- No reply at all? Port 22 is blocked. Run this, then push again:

  ```sh
  git remote set-url origin ssh://git@ssh.github.com:443/<username>/fido-lab-demo.git
  ```

- Refused because of a private email address? Use your `noreply` address from <https://github.com/settings/emails>:

  ```sh
  git config user.email "<your noreply address>"
  git commit --amend --reset-author --no-edit -S
  ```

  ```sh
  git push -u origin main
  ```

</details>

### Lab 2, step 5: See "Verified"

1. Open `https://github.com/<username>/fido-lab-demo/commits`
2. Find **My first signed commit**. Next to it is a label: **Verified**.
3. Click the label. GitHub shows the key that signed the commit.

<details>
<summary>Not what you see?</summary>

- It says **Unverified**? The commit email is not a verified email on your account, or the key is not a Signing Key (step 3).
- No label at all? The commit is not signed. Check step 1, then sign the commit again and push it:

  ```sh
  git commit --amend --no-edit -S
  ```

  ```sh
  git push -f origin main
  ```

</details>

### Lab 2, extra: Check it yourself

Only if there is time. Git can check the signature on your own laptop, with a list of keys you trust.

```sh
echo "<your GitHub email> $(cat ../id_ed25519_sk.pub)" > ../allowed_signers
```

```sh
git config gpg.ssh.allowedSignersFile ../allowed_signers
git log --show-signature -1
```

You should see something like this, with no PIN and no touch:

```text
Good "git" signature for <your GitHub email> with ED25519-SK key SHA256:…
```

<details>
<summary>Not what you see?</summary>

- "No principal matched"? Your key is not in the list. Check the email in the first command.
- Windows PowerShell? Use Git Bash for this step.

</details>

---

## Lab 3: Lose the laptop

Delete the key files, then get them back from the security key.

Finish Lab 2 first. Its `demo` repository uses the key file that you delete here.

### Lab 3, step 1: Lose the laptop

```sh
cd ..
rm ./id_ed25519_sk*
ls
```

You should see:

```text
demo
```

Only the `demo` folder is left (and `allowed_signers`, if you did the extra step). The key files are gone.

### Lab 3, step 2: Get the key back

> **Windows:** this command needs an administrator terminal. That terminal starts in `C:\Windows\System32`, so go back to your `fido-lab` folder first.

Type your PIN. If the key blinks, touch it. When it asks for a passphrase, press Enter twice.

```sh
ssh-keygen -K
```

You should see something like this:

```text
Enter PIN for authenticator:
You may need to touch your authenticator to authorize key download.
Enter passphrase for "id_ed25519_sk_rk_lab" (empty for no passphrase):
Saved ED25519-SK key ssh:lab to id_ed25519_sk_rk_lab
```

<details>
<summary>Not what you see?</summary>

- Asked for a passphrase? Press Enter twice for none.
- More files than expected? `-K` saves every SSH key that is stored on the security key.
- Windows, and "Unable to load resident keys: invalid format"? The terminal is not an administrator terminal.
- Windows, and no administrator rights on this laptop? Watch this lab on the screen.

</details>

### Lab 3, step 3: Sign in from the new laptop

```sh
ssh -T -o IdentitiesOnly=yes -i ./id_ed25519_sk_rk_lab git@github.com
```

> **Windows:** the file name has an extra ID at the end. Type `./id_ed25519_sk_rk_lab`, then press Tab to complete it. The PIN goes in the Windows Security window. If the terminal also asks for a PIN, press Enter.

You should see the same as in Lab 1:

```text
Enter PIN for ED25519-SK key ./id_ed25519_sk_rk_lab:
Confirm user presence for key ED25519-SK SHA256:…
User presence confirmed
Hi <username>! You've successfully authenticated, but GitHub does not provide shell access.
```

<details>
<summary>Not what you see?</summary>

- No such file? Use the name that `ls` shows. On Windows it has an extra ID at the end. If you used `ecdsa-sk` in Lab 1, it starts with `id_ecdsa_sk_rk_lab`.
- Permission denied? Check the file name. It starts with `id_ed25519_sk_rk_lab`.

</details>

This is not a backup. If you lose the security key, the SSH key is gone. Add a second security key, with its own SSH key, to GitHub and to your servers.

---

## Lab 4: Attestation

Prove that a key was created on a real security key. You create the key, we check it on screen.

### Lab 4, step 1: Create an attested key

Run this in the `fido-lab` folder.

```sh
openssl rand -out challenge.bin 128
ssh-keygen -t ed25519-sk -N '' -f ./id_ed25519_sk_att -O challenge=challenge.bin -O write-attestation=attestation.bin
```

> **Windows PowerShell:** type `-N '""'` in place of `-N ''`.

Touch the key when it blinks. You should see something like this:

```text
You may need to touch your authenticator to authorize key generation.
Your identification has been saved in ./id_ed25519_sk_att
Your FIDO attestation certificate has been saved in attestation.bin
```

<details>
<summary>Not what you see?</summary>

- Asked for a passphrase? Press Enter twice. This is not your PIN.
- Asked for a PIN? Type the PIN of your security key.
- No `openssl`? Watch this step, and try it later. PowerShell on Windows does not have it by default, but Git for Windows comes with one:

  ```powershell
  & "C:\Program Files\Git\usr\bin\openssl.exe" rand -out challenge.bin 128
  ```

- "invalid format" or "feature not supported"? Use `-t ecdsa-sk`, as in Lab 1.

</details>

### Lab 4, step 2: Watch: check the attestation

Nothing to type. We run the checker on our key, and you watch. To run it yourself later, see [Check an attestation yourself](#check-an-attestation-yourself).

---

## After the workshop

### Use it on your real machine

The same setup as today, with the key in `~/.ssh` and Git settings for every repository.

```sh
ssh-keygen -t ed25519-sk -O resident -O verify-required
```

```sh
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519_sk.pub
git config --global commit.gpgsign true
git config --global gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers
```

Then:

1. Add `~/.ssh/id_ed25519_sk.pub` to GitHub twice: as an Authentication Key and as a Signing Key.
2. Put your email and that public key in `~/.ssh/allowed_signers`:

   ```sh
   echo "<your GitHub email> $(cat ~/.ssh/id_ed25519_sk.pub)" >> ~/.ssh/allowed_signers
   ```

3. Use a commit email that is verified on GitHub.

On Windows, also tell Git to use the ssh that comes with Windows, for every repository:

```powershell
git config --global core.sshCommand "C:/Windows/System32/OpenSSH/ssh.exe"
```

If signing a commit fails on Windows, also run:

```powershell
git config --global gpg.ssh.program "C:/Windows/System32/OpenSSH/ssh-keygen.exe"
```

Before you rely on it, set up a second security key as a backup. If your only key is lost, the SSH key is lost with it.

### Use it on your own servers

GitHub was only the example. Any SSH server with OpenSSH 8.2 or newer accepts this key.

After Lab 3, your files are called `id_ed25519_sk_rk_lab` and `id_ed25519_sk_rk_lab.pub`. Use those names in the commands below.

```sh
ssh-copy-id -i ./id_ed25519_sk.pub user@server
ssh -o IdentitiesOnly=yes -i ./id_ed25519_sk user@server
```

Windows has no `ssh-copy-id`. Paste the `.pub` line into `~/.ssh/authorized_keys` on the server, or pipe it there:

```powershell
type .\id_ed25519_sk.pub | ssh user@server "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"
```

Only the `.pub` file goes to the server. To make a server require the PIN, put `verify-required` in front of the key in `~/.ssh/authorized_keys`. This option needs OpenSSH 8.4 or newer on the server.

```text
verify-required sk-ssh-ed25519@openssh.com AAAAGnNr… you@laptop
```

No server to try it on? The [keys exercise](../exercises/keys/README.md) builds a test server with Docker.

### Look inside your key file

`cat` shows a key file only as encoded text. A small tool in this repository decodes it. We show its output on the "What Landed on Disk" slide.

You need Python 3.10 or newer and a copy of this repository. Set up the tools once, in the `tools` folder of the repository:

```sh
python3 -m venv venv
source venv/bin/activate
pip install fido2 requests PyYAML
```

Then go to your `fido-lab` folder and run it. Put the path to the repository in place of `<repo>`. After Lab 3, your file is called `id_ed25519_sk_rk_lab`.

```sh
python3 <repo>/tools/openssh-key-v1.py id_ed25519_sk
```

You should see something like this (shortened):

```text
private_keys:
- app: ssh:lab
  flags:
  - up_required
  - uv_required
  - resident_key
  handle_hex: a3f1c2…
  keytype: sk-ssh-ed25519@openssh.com
  public_key: 5a5a15…
```

`app` is the name you chose. `flags` are your options: touch (`up_required`), PIN (`uv_required`) and resident. `handle_hex` is the key handle. There is no private key in the file.

### Check an attestation yourself

Set up the Python tools as in [Look inside your key file](#look-inside-your-key-file). Then download the FIDO metadata once, in the `tools` folder:

```sh
curl -Ls https://mds.fidoalliance.org/ --output mds.jwt
```

Then go to your `fido-lab` folder and run it. Put the path to the repository in place of `<repo>`:

```sh
python3 <repo>/tools/ssh-sk-attest.py --key id_ed25519_sk_att.pub --attestation attestation.bin --challenge challenge.bin --mds <repo>/tools/mds.jwt
```

You should see a line like this, with the make and model of your security key:

```text
valid attestation for hardware authenticator (<AAGUID>): <make and model>
```

### More labs

Four longer labs in this repository, for your own pace. They use their own folders and file names, so follow each page as written.

- [Check an attestation yourself](../exercises/attest/README.md). Needs Python and `fido2-token`.
- [SSH certificates on a security key](../exercises/certs/README.md). Needs Docker and `fido2-token`.
- [Safer agent forwarding](../exercises/forward/README.md). Needs Docker.
- [Sign any file](../exercises/sign/README.md), not only Git commits. Docker is only for the optional last part.

### Clean up

- **GitHub keys:** delete `Workshop key` at <https://github.com/settings/keys>, under Authentication Keys and under Signing Keys.
- **GitHub repository:** delete `fido-lab-demo` on its Settings page.
- **Your laptop:** delete the `fido-lab` folder.
- **Your security key:** Lab 1 stored one entry, `ssh:lab`. Remove it with the app from the maker of your key, or with these two commands. The first one shows the credential id:

  ```sh
  fido2-token -L -k ssh:lab <device>
  ```

  ```sh
  fido2-token -D -i <credential id> <device>
  ```

Your security key still has the PIN you set today. Remember it, or change it with `fido2-token -C <device>`.

### Read more

- [Securing SSH with FIDO2](https://developers.yubico.com/SSH/Securing_SSH_with_FIDO2.html) (Yubico)
- [ssh-keygen manual](https://man.openbsd.org/ssh-keygen), section "FIDO AUTHENTICATOR" (OpenSSH)
- [About commit signature verification](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification) (GitHub Docs)
- [Using SSH over the HTTPS port](https://docs.github.com/en/authentication/troubleshooting-ssh/using-ssh-over-the-https-port) (GitHub Docs)
