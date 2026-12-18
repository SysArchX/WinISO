#!/usr/bin/env bash
#
# Builds a noarch .rpm for WinISO (Fedora, RHEL, openSUSE) with rpmbuild.
# Usage: packaging/build_rpm.sh
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

VERSION="$(python3 - <<'PY'
import re
print(re.search(r'__version__\s*=\s*"([^"]+)"', open("src/WinIso/miscellaneous.py").read()).group(1))
PY
)"

NAME="winiso"
WORK="$ROOT/build/rpm"
DIST="$ROOT/dist"

echo ">> $NAME ${VERSION} (rpm)"

rm -rf "$WORK"
mkdir -p "$WORK/BUILD" "$WORK/RPMS" "$WORK/SOURCES" "$WORK/SPECS" "$WORK/SRPMS"

# Source tarball from the working tree (keeps uncommitted changes)
tar --exclude=.git --exclude=build --exclude=dist --exclude=__pycache__ \
    --exclude='*.pyc' --exclude='*.deb' --exclude='*.rpm' \
    --transform "s,^\./,${NAME}-${VERSION}/," \
    -czf "$WORK/SOURCES/${NAME}-${VERSION}.tar.gz" .

sed "s/@VERSION@/${VERSION}/" packaging/rpm/winiso.spec.in > "$WORK/SPECS/${NAME}.spec"

rpmbuild --define "_topdir $WORK" -bb "$WORK/SPECS/${NAME}.spec"

mkdir -p "$DIST"
rm -f "$DIST"/${NAME}-*.rpm
cp "$WORK"/RPMS/noarch/*.rpm "$DIST/"

echo ">> built:"
ls -1 "$DIST"/*.rpm
