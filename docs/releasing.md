# Releasing signed versions

Starting with 0.4.1, every release of Mineral Glass is a git tag `vX.Y.Z` signed with the release key.
The AUR package `mineral-glass` builds from that tag and checks the signature, so an
unsigned or wrongly signed tag fails the build.

The release key belongs to the maintainer. Agents and scripts never create,
read, copy or use the private key or its passphrase; they only use the public
fingerprint.

## Release key

- Fingerprint: `9A4554E8F9C1AEE5DEAE83FD95423928DE04E860`
- Public key: [`KEYS.asc`](../KEYS.asc) at the top of this repository.

## Cutting a release (maintainer)

Build and test the release commit first, then push it to `main`. A tag
stays on the commit it labels, even after a later push. Choose a new version
if a tag is already public. From the tested checkout, replace `X.Y.Z` and
`COMMIT` with the version and the exact tested commit:

```sh
git show --no-patch --oneline COMMIT
git -c gpg.format=openpgp tag -s -u 9A4554E8F9C1AEE5DEAE83FD95423928DE04E860 \
    -m "Mineral Glass X.Y.Z" vX.Y.Z COMMIT
git verify-tag vX.Y.Z
git rev-parse 'vX.Y.Z^{commit}'
```

Check that the signature is good, its fingerprint matches the one above and
the commit is the one tested. Then run `git push origin refs/tags/vX.Y.Z`.
When writing GitHub release notes, select that existing tag.

## AUR PKGBUILD

The AUR `PKGBUILD` is kept on the AUR, not in this repository. It uses the
signed tag as its source:

```sh
makedepends+=('git')
source=("$pkgname::git+$url.git#tag=v$pkgver?signed")
sha256sums=('SKIP')
validpgpkeys=('9A4554E8F9C1AEE5DEAE83FD95423928DE04E860')
```

`?signed` makes makepkg run `git verify-tag` and reject a tag that is not signed
by a key in `validpgpkeys`. The checksum is `SKIP` because the source is a git
checkout; the signature on the tag (which pins the commit) replaces it.

The Git source directory is `"$pkgname"`. Update `pkgver` and reset `pkgrel`
to `1` for a new upstream version.

## Checks before publishing

```sh
gpg --import keys/pgp/9A4554E8F9C1AEE5DEAE83FD95423928DE04E860.asc
makepkg --verifysource -f          # must pass
GNUPGHOME="$(mktemp -d)" makepkg --verifysource -f   # must FAIL: key not known
makepkg --printsrcinfo > .SRCINFO
```

Also try a throwaway unsigned tag in a fork or local mirror and confirm
`makepkg --verifysource` refuses it.

