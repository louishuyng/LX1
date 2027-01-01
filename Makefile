BLOOD ?= blood
APP := build/Muoi.app
HOME_APP := $(HOME)/Applications/Muoi.app
# Your Developer ID when the keychain has one, so macOS keeps the app's permissions between builds.
DEVELOPER_ID := $(shell security find-identity -v -p codesigning | sed -n 's/.*"\(Developer ID Application: .*\)"/\1/p' | head -1)
SIGN_AS ?= $(or $(DEVELOPER_ID),-)

# The notarytool keychain profile. CONTRIBUTING.md says how to make it.
NOTARY ?= muoi
VERSION := $(shell plutil -extract CFBundleShortVersionString raw app/Info.plist)
DMG := build/Muoi-$(VERSION).dmg
# What a running Muỗi updates itself with, and the key that signs it.
ZIP := build/Muoi-$(VERSION).zip
UPDATE_KEY ?= $(HOME)/.config/muoi-release/update.key
RELEASE := build/release
REPO := louishuyng/muoi
TAP ?= git@github.com:louishuyng/homebrew-muoi.git
OLDEST_MACOS := $(shell plutil -extract LSMinimumSystemVersion raw app/Info.plist)

.PHONY: toolchain rules check app install dmg notarized notes update-key release-files upload tap publish proofs budget rest extension try check-extension store store-pack store-upload clean

# The compiler version that package.blood asks for, by an installer that checks its SHA-256.
BLOOD_VERSION := $(shell sed -n 's/.*toolchain: "\(.*\)".*/\1/p' package.blood)
BLOOD_INSTALLER := https://raw.githubusercontent.com/anomalyco/blood/08608f3ed2b12b29c6b3fd88f453db0c4665f990/tools/install/install.sh

toolchain:
	mkdir -p build
	curl -fsSL -o build/install-blood.sh $(BLOOD_INSTALLER)
	sh build/install-blood.sh --version $(BLOOD_VERSION)
	$(if $(GITHUB_PATH),echo "$(HOME)/.blood/bin" >> "$(GITHUB_PATH)")

# Who may call whom between the folders of src/, and what is always a mistake.
rules:
	$(BLOOD) run tools/layers.blood -- src
	@mkdir -p build
	@$(BLOOD) lint --json > build/lint.json || true
	$(BLOOD) run tools/lint.blood -- build/lint.json

# Every order of events when two apps trade places in an update.
proofs:
	cd proofs/trade && $(BLOOD) pkg fetch && $(BLOOD) test .

# What this tree costs, next to bench/budget.txt. With against=<folder>, also next to the tree in there,
# which must be a copy that nobody works in: git worktree add --detach build/main origin/main
against ?=
budget: build/budget
	build/budget $(against)

# What Muỗi costs while hidden, on a Mac with a display.
rest: app
	for place in corner "in bar" hidden; do python3 tools/rest-trial.py --mascot "$$place" || exit 1; done
	python3 tools/rest-trial.py --screens

build/budget: tools/budget/src/budget.blood
	$(BLOOD) pkg fetch
	mkdir -p build
	cd tools/budget && $(BLOOD) test . && $(BLOOD) build budget.main -o ../../build/budget

check:
	$(BLOOD) pkg fetch
	$(BLOOD) check --all-errors .
	$(MAKE) rules
	$(MAKE) proofs
	$(MAKE) check-translate
	$(MAKE) check-system
	python3 tools/test-entitlements.py
	python3 tools/test-uninstall.py
	python3 tools/test-storage.py
	clang -fobjc-arc -framework Cocoa -framework QuartzCore tools/panel-focus.m -o build/panel-focus
	build/panel-focus
	clang -fobjc-arc -framework Cocoa -framework QuartzCore tools/mask-window.m -o build/mask-window
	build/mask-window
	clang -fobjc-arc -framework AppKit -framework UserNotifications tools/test-notify.m -o build/test-notify
	build/test-notify
	$(BLOOD) test .

.PHONY: check-system
check-system:
	@mkdir -p build
	@set -e; for test in awake wireless muoi-sound muoi-desktop eject logo; do \
		clang -std=c23 -fobjc-arc -Wall -Werror -framework AppKit -framework Foundation -framework CoreServices \
			-framework CoreWLAN -framework CoreLocation -framework CoreBluetooth -framework IOBluetooth \
			-framework CoreAudio -framework DiskArbitration -framework IOKit \
			tools/test-$$test.m -o build/test-$$test; \
		build/test-$$test; \
	done

.PHONY: check-translate
check-translate:
	python3 tools/test-translate-cancel.py

app:
	$(BLOOD) pkg fetch
	mkdir -p $(APP)/Contents/MacOS $(APP)/Contents/Resources
ifeq ($(BLOOD_VERSION),0.0.22)
	sh tools/build-panel.sh "$(BLOOD)" "$(CURDIR)/$(APP)/Contents/MacOS/Muoi"
else
	$(BLOOD) build muoi.main -o $(APP)/Contents/MacOS/Muoi
endif
	xcrun swiftc -O -parse-as-library -Xlinker -x app/Uninstall.swift app/Storage.swift -o $(APP)/Contents/MacOS/MuoiUninstall
	codesign --force --options runtime $(if $(filter -,$(SIGN_AS)),,--timestamp) --sign "$(SIGN_AS)" $(APP)/Contents/MacOS/MuoiUninstall
	mkdir -p $(APP)/Contents/PlugIns/Translate.bundle/Contents/MacOS
	cp app/Translate.plist $(APP)/Contents/PlugIns/Translate.bundle/Contents/Info.plist
	xcrun swiftc -target $(shell uname -m)-apple-macosx15.0 -O -parse-as-library -Xlinker -x -Xlinker -bundle -module-name MuoiTranslate app/Translate.swift -o $(APP)/Contents/PlugIns/Translate.bundle/Contents/MacOS/Translate
	codesign --force --options runtime $(if $(filter -,$(SIGN_AS)),,--timestamp) --sign "$(SIGN_AS)" $(APP)/Contents/PlugIns/Translate.bundle
	cp app/Info.plist $(APP)/Contents/Info.plist
	cp app/AppIcon.icns $(APP)/Contents/Resources/AppIcon.icns
	cp art/punk/M[67]?-app.svg art/punk/M[67]?-body.svg art/punk/M[67]?-mask.svg $(APP)/Contents/Resources/
	for id in blood-rush homebrew ports; do \
		mkdir -p "$(APP)/Contents/Resources/extensions/$$id" && \
		cp "extensions/$$id/icon.png" "$(APP)/Contents/Resources/extensions/$$id/" || exit 1; \
	done
	cp app/emoji.tsv app/Unicode-LICENSE.txt $(APP)/Contents/Resources/
	rm -rf $(APP)/Contents/Resources/sounds
	cp -R app/sounds $(APP)/Contents/Resources/sounds
	codesign --force --options runtime --entitlements app/Entitlements.plist $(if $(filter -,$(SIGN_AS)),,--timestamp) --sign "$(SIGN_AS)" $(APP)
	python3 tools/test-entitlements.py $(APP)

install: app
	-pkill -x Muoi
	mkdir -p $(HOME)/Applications
	rm -rf $(HOME_APP)
	cp -R $(APP) $(HOME_APP)
	open $(HOME_APP)

dmg: app
	$(call pack)

# The app is stapled before it is packed, so a copy taken out of the image also opens offline.
notarized: app
	ditto -c -k --keepParent $(APP) build/Muoi.zip
	xcrun notarytool submit build/Muoi.zip --keychain-profile $(NOTARY) --wait
	xcrun stapler staple $(APP)
	rm build/Muoi.zip
	rm -f $(ZIP)
	ditto -c -k --keepParent $(APP) $(ZIP)
	$(call pack)
	xcrun notarytool submit $(DMG) --keychain-profile $(NOTARY) --wait
	xcrun stapler staple $(DMG)
	spctl --assess --type open --context context:primary-signature --verbose $(DMG)
	spctl --assess --type execute --verbose $(APP)

define pack
	rm -rf build/image $(DMG) build/Muoi-pack-raw.dmg
	mkdir -p build/image
	cp -R $(APP) build/image/
	ln -s /Applications build/image/Applications
	hdiutil create -quiet -volname Muỗi -srcfolder build/image -format UDRW build/Muoi-pack-raw.dmg
	hdiutil convert -quiet build/Muoi-pack-raw.dmg -format ULFO -o $(DMG)
	rm -rf build/image build/Muoi-pack-raw.dmg
	codesign --force $(if $(filter -,$(SIGN_AS)),,--timestamp) --sign "$(SIGN_AS)" $(DMG)
endef

# The part of CHANGELOG.md for this version, with its pictures from the tag. Fails when there is none.
notes:
	@awk '/^## /{on=($$2=="$(VERSION)"); next} on{gsub(/\]\(docs\/media\//, "](https://raw.githubusercontent.com/$(REPO)/v$(VERSION)/docs/media/"); print; if(NF)some=1} END{exit !some}' CHANGELOG.md

build/sign: src/update/sign.blood src/update/release.blood src/update/update_run.blood src/system/signed.blood
	mkdir -p build
	$(BLOOD) build muoi.sign.main -o $@

# Once, before the first release. Put the public key it prints in RELEASE_KEYS of src/update/release.blood.
update-key: build/sign
	umask 077 && mkdir -p "$(dir $(UPDATE_KEY))" && build/sign key "$(UPDATE_KEY)"

# All that a release holds, from what `make notarized` built: proven to be ours, and signed for the updater.
release-files: build/sign
	build/sign check $(APP) $(DMG) $(VERSION)
	rm -rf $(RELEASE) && mkdir -p $(RELEASE)
	cp $(DMG) $(ZIP) $(RELEASE)
	cd $(RELEASE) && shasum -a 256 Muoi-* > SHA256SUMS.txt
	build/sign sign "$(UPDATE_KEY)" $(ZIP) $(VERSION) $(OLDEST_MACOS) > $(RELEASE)/update.txt

# GitHub shows the release only once every file is up. One that is there already stays, so this can run again.
upload:
	$(MAKE) -s notes > build/notes.md
	gh release view v$(VERSION) --repo $(REPO) > /dev/null 2>&1 || gh release create v$(VERSION) $(RELEASE)/* --repo $(REPO) --verify-tag --latest --title "Muỗi $(VERSION)" --notes-file build/notes.md

# The Homebrew cask for this version, pushed to the tap. The hash is that of the image people download: a
# second build of the same version has another.
tap:
	rm -rf build/tap
	git clone --quiet --depth 1 $(TAP) build/tap
	mkdir -p build/tap/Casks
	curl -fsSL -o build/SHA256SUMS.txt https://github.com/$(REPO)/releases/download/v$(VERSION)/SHA256SUMS.txt
	grep -q ' Muoi-$(VERSION)[.]dmg$$' build/SHA256SUMS.txt
	sed -e 's/@VERSION@/$(VERSION)/' -e "s/@SHA256@/$$(sed -n 's/  Muoi-$(VERSION)[.]dmg$$//p' build/SHA256SUMS.txt)/" app/muoi.rb > build/tap/Casks/muoi.rb
	cd build/tap && git add Casks/muoi.rb && { git diff --cached --quiet || { git commit --quiet -m "muoi $(VERSION)" && git push --quiet; }; }

# What the release workflow does, from this Mac: for a version whose tag is pushed.
publish: notarized
	$(MAKE) release-files
	$(MAKE) upload
	$(MAKE) tap

# The extension that a command is about, as in `make try id=my-tool`.
id ?=
MINE := $(HOME)/.config/muoi/extensions
# Signs the list of the extension store. It is not the key that signs the app.
STORE_KEY ?= $(HOME)/.config/muoi-release/store.key

define need_id
	@printf %s '$(id)' | LC_ALL=C grep -Eqx '[a-z0-9][a-z0-9-]{1,31}' || { echo 'Add id=my-tool: 2 to 32 of a-z, 0-9 and -'; exit 1; }
endef

build/store-tool: $(wildcard src/extensions/*.blood src/system/*.blood src/text/*.blood) package.blood
	mkdir -p build
	$(BLOOD) build muoi.store_tool.main -o $@

# Starts a new extension from extensions/_template.
extension:
	$(need_id)
	@test ! -e 'extensions/$(id)' || { echo 'extensions/$(id) is there already'; exit 1; }
	@cp -R extensions/_template 'extensions/$(id)'
	@title="$$(echo '$(id)' | awk -F- '{for (i = 1; i <= NF; i++) $$i = toupper(substr($$i, 1, 1)) substr($$i, 2)} 1')" && \
		sed -i '' -e 's/my-tool/$(id)/' -e "s/My Tool/$$title/" 'extensions/$(id)/muoi.json' 'extensions/$(id)/README.md'
	@echo 'Now change what is in extensions/$(id), then run make try id=$(id)'

# Links the extension into the Muỗi on this Mac, so that a change shows the next time it opens.
try:
	$(need_id)
	@test -f 'extensions/$(id)/muoi.json' || { echo 'There is no extensions/$(id)'; exit 1; }
	@test ! -e '$(MINE)/$(id)' && test ! -L '$(MINE)/$(id)' || { echo '$(MINE)/$(id) is there already: move it away first'; exit 1; }
	@mkdir -p '$(MINE)'
	@ln -s '$(CURDIR)/extensions/$(id)' '$(MINE)/$(id)'
	@echo 'Open Muỗi and type its name. Take it out with: rm $(MINE)/$(id)'

check-extension: build/store-tool
	$(need_id)
	@build/store-tool check 'extensions/$(id)'

# Packs all of extensions/, signs the list and puts both where Muỗi looks.
store: store-pack
	$(MAKE) store-upload

store-pack: build/store-tool
	rm -rf build/store
	build/store-tool pack extensions build/store "$(STORE_KEY)" "$$(date +%s)"

# The release must never be the latest one: Muỗi looks there for its own update. The list goes last,
# so that it never names a zip that is not there yet.
store-upload:
	test -f build/store/store.txt
	gh release view store > /dev/null || gh release create store --prerelease --latest=false --title "Extension store" --notes "What Muỗi reads for its extension store. To install Muỗi, take the latest release."
	gh release upload store build/store/*.zip --clobber
	gh release upload store build/store/store.txt --clobber

clean:
	rm -rf build
