#!/usr/bin/env bash

set -euo pipefail

SRC_DIR="./man1"
DEST_DIR="${HOME}/.local/share/man/man1"

mkdir -p "$DEST_DIR"

echo "Installing manpages into $DEST_DIR"

cp "$SRC_DIR"/*.1 "$DEST_DIR/"

echo "Creating primitive aliases"

# Some primitives map to more than one page, so this is a bit imperfect
while read -r primitive target; do
    [ -z "${primitive:-}" ] && continue

    ln -sf "${DEST_DIR}/${target}" "${DEST_DIR}/${primitive}.1"

    echo "  $primitive -> ${target}"

done <<'EOF'
= eq.1
=. eqdot.1

A. acapdot.1

a: aco.1
a. adot.1

&: ampco.1
&. ampdot.1
&.: ampdotco.1
& ampv.1
u&v ampv.1
m&v ampm.1
u&n ampm.1

assert. assertdot.1

@ at.1
@: atco.1
@. atdot.1

! bang.1
!: bangco.1
!. bangdot.1

| bar.1
|: barco.1
|. bardot.1

b. bdot.1

break. breakdot.1

\ bslash.1
\. bslashdot.1

C. ccapdot.1
c. cdot.1

: coa.1
:: coco.1
:. codot.1

, comma.1
,: commaco.1
,. commadot.1

continue. continuedot.1

{ curlylf.1
{: curlylfco.1
{:: curlylfcoco.1
{. curlylfdot.1

} curlyrt.1
}: curlyrtco.1
}. curlyrtdot.1

D: dcapco.1
D. dcapdot.1

d. ddot.1

$ dollar.1
$: dollarco.1
$. dollardot.1

. dot.1

E. ecapdot.1

e. edot.1

else. elsedot.1

= eq.1
=: eqco.1
=. eqdot.1

F. fcap.1
F.. fcap.1
F.: fcap.1
F: fcap.1
F:. fcap.1
F:: fcap.1

f. fdot.1

for. fordot.1

!: Foreigns.1

fgh fork.1
(fgh) fork.1

goto. gotodot.1

` grave.1
`: graveco.1

> gt.1
>: gtco.1
>. gtdot.1

^ hat.1
^: hatco.1
^. hatdot.1

H. hcapdot.1

uv hook.1
(uv) hook.1

I. icapdot.1

i: ico.1
i. idot.1

if. ifdot.1

j. jdot.1

L: lcapco.1
L. lcapdot.1

< lt.1
<: ltco.1
<. ltdot.1

M. mcapdot.1

m. mdot.1

- minus.1
-: minusco.1
-. minusdot.1

NB. ncapbcapdot.1

# number.1
#: numberco.1
#. numberdot.1

o. odot.1

p: pco.1
p. pdot.1
p.. pdotdot.1

% percent.1
%: percentco.1
%. percentdot.1

+ plus.1
+: plusco.1
+. plusdot.1

q: qco.1

? query.1
?. querydot.1

" quote.1
": quoteco.1
". quotedot.1

r. rdot.1

return. returndot.1

S: scapco.1

s: sco.1

select. selectdot.1

; semi.1
;: semico.1
;. semidot.1
;.0 semidot0.1
;.1 semidot1.1
;.2 semidot1.1
;.3 semidot3.1

/ slash.1
/: slashco.1
/. slashdot.1

[ squarelf.1
[: squarelfco.1
[. squarelfdot.1

] squarert.1
]: squarertco.1
]. squarertdot.1

* star.1
*: starco.1
*. stardot.1

T. tcapdot.1

t. tdot.1

throw. throwdot.1

~ tilde.1
~: tildeco.1
~. tildedot.1
m~ tildem.1

try. trydot.1

u: uco.1
u. udot.1

_ under.1
__ under.1
_: underco.1
__: underco.1
_. underdot.1

while. whiledot.1

x: xco.1

Z: zcapco.1

_9: zeroco.1
_8: zeroco.1
_7: zeroco.1
_6: zeroco.1
_5: zeroco.1
_4: zeroco.1
_3: zeroco.1
_2: zeroco.1
_1: zeroco.1
0: zeroco.1
1: zeroco.1
2: zeroco.1
3: zeroco.1
4: zeroco.1
5: zeroco.1
6: zeroco.1
7: zeroco.1
8: zeroco.1
9: zeroco.1
EOF

if command -v mandb >/dev/null 2>&1; then
    echo "Updating man database"
    mandb "$HOME/.local/share/man" >/dev/null 2>&1 || true
fi

echo "Done."
