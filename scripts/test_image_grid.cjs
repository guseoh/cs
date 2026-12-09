const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");

class Element {
  constructor(tag = "div", options = {}) {
    this.tagName = tag.toUpperCase();
    this.nodeName = this.tagName;
    this.children = [];
    this.attributes = options.attr || {};
    this.cls = options.cls || "";
    this.textContent = options.text || "";
    this.style = {};
    this.listeners = {};
  }
  createEl(tag, options) { const el = new Element(tag, options); this.children.push(el); el.parentElement = this; el.ownerDocument = this.ownerDocument; return el; }
  createDiv(options) { return this.createEl("div", options); }
  setAttribute(key, value) { this.attributes[key] = value; }
  getAttribute(key) { return this.attributes[key]; }
  addClass(cls) { this.cls = cls; }
  addEventListener(event, handler) { this.listeners[event] = handler; }
  appendChild(el) { this.children.push(el); el.parentElement = this; }
  remove() { if (this.parentElement) this.parentElement.children = this.parentElement.children.filter(el => el !== this); }
}
class TFile { constructor(name) { this.name = name; } }
class Plugin {
  registerEvent() {}
  registerMarkdownCodeBlockProcessor(name, processor) { this.name = name; this.processor = processor; }
}
function makeDocument() {
  const document = {
    body: new Element("body"),
    createElement(tag) {
      const element = new Element(tag);
      element.ownerDocument = this;
      return element;
    },
    keydown: new Set(),
    addEventListener(event, handler) {
      assert.equal(event, "keydown");
      this.keydown.add(handler);
    },
    removeEventListener(event, handler) {
      assert.equal(event, "keydown");
      this.keydown.delete(handler);
    },
    pressEscape() {
      for (const handler of [...this.keydown]) handler({ key: "Escape" });
    }
  };
  document.body.ownerDocument = document;
  return document;
}
function harness() {
  const document = makeDocument();
  const source = fs.readFileSync(path.join(__dirname, "../.obsidian/plugins/image-grid/main.js"), "utf8");
  const context = { module: { exports: {} }, require: name => { assert.equal(name, "obsidian"); return { Plugin, TFile }; }, document, console: { warn() {} } };
  vm.runInNewContext(source, context);
  const plugin = new context.module.exports.default();
  const workspaceEvents = {};
  plugin.app = {
    workspace: { on(event, handler) { workspaceEvents[event] = handler; } },
    metadataCache: { getFirstLinkpathDest: name => name === "missing.svg" ? null : new TFile(name) },
    vault: { getResourcePath: file => "app://vault/" + file.name }
  };
  plugin.onload();
  assert.equal(plugin.name, "image-grid");
  function render(source, ownerDocument = document) {
    const root = ownerDocument.createElement("div");
    plugin.processor(source, root, { sourcePath: "Study/test.md" });
    return root.children[0];
  }
  return { render, document, plugin, workspaceEvents };
}
test("legacy size and bare image never expose a path caption", () => {
  const { render } = harness();
  const grid = render("columns: 2\ngap: 8\n![[Attachments/diagrams/a.svg|350]]\n![[b.png]]");
  assert.equal(grid.style.gridTemplateColumns, "repeat(2, 1fr)");
  assert.equal(grid.style.gap, "8px");
  for (const cell of grid.children) {
    const figure = cell.children[0];
    assert.equal(figure.nodeName, "FIGURE");
    assert.equal(figure.children.length, 1);
    assert.equal(figure.children[0].attributes.alt, "");
    assert.equal(figure.children[0].attributes.loading, "lazy");
  }
  assert.equal(grid.children[0].children[0].children[0].style.maxWidth, "350px");
});
test("caption alone and caption with width are rendered once as plain text", () => {
  const { render } = harness();
  const grid = render("![[a.svg|필드 직접 접근|350]]\n![[b.svg|<b>메서드를 통한 접근</b>]]\n![[c.svg||350]]");
  const first = grid.children[0].children[0];
  const second = grid.children[1].children[0];
  assert.equal(first.children.length, 2);
  assert.equal(first.children[0].attributes.alt, "필드 직접 접근");
  assert.equal(first.children[0].style.maxWidth, "350px");
  assert.equal(first.children[1].nodeName, "FIGCAPTION");
  assert.equal(first.children[1].textContent, "필드 직접 접근");
  assert.equal(second.children[1].textContent, "<b>메서드를 통한 접근</b>");
  assert.equal(second.children[0].style.maxWidth, undefined);
  assert.equal(grid.children[2].children[0].children.length, 1);
});
test("defaults, missing files and invalid options", () => {
  const { render } = harness();
  const grid = render("![[missing.svg]]\n![[a.svg|caption|oops]]\n![[b.svg|123|350]]");
  assert.equal(grid.style.gridTemplateColumns, "repeat(3, 1fr)");
  assert.equal(grid.style.gap, "4px");
  assert.equal(grid.children.length, 2);
  assert.match(grid.children[0].children[0].textContent, /Image not found/);
  assert.equal(grid.children[1].children[0].children[1].textContent, "123");
});
test("lightbox still opens and closes with Escape", () => {
  const { render, document } = harness();
  const grid = render("![[a.svg|설명|350]]");
  grid.children[0].listeners.click();
  const overlay = document.body.children[0];
  assert.equal(overlay.cls, "image-grid-lightbox");
  assert.equal(overlay.children[0].attributes.alt, "설명");
  assert.equal(overlay.children[0].attributes.src, "app://vault/a.svg");
  document.pressEscape();
  assert.equal(document.keydown.size, 0);
  assert.equal(document.body.children.length, 0);
});


test("lightbox removes its Escape listener every time the backdrop closes it", () => {
  const { render, document } = harness();
  const cell = render("![[a.svg]]").children[0];
  for (let index = 0; index < 3; index++) {
    cell.listeners.click();
    const overlay = document.body.children[0];
    assert.equal(document.keydown.size, 1);
    overlay.listeners.click({ target: overlay.children[0] });
    assert.equal(document.keydown.size, 1);
    overlay.listeners.click({ target: overlay });
    assert.equal(document.body.children.length, 0);
    assert.equal(document.keydown.size, 0);
  }
});

test("a pop-out owns its lightbox and Escape leaves the main window alone", () => {
  const { render, document } = harness();
  const popout = makeDocument();
  render("![[a.svg]]").children[0].listeners.click();
  render("![[b.svg]]", popout).children[0].listeners.click();
  assert.equal(popout.body.children.length, 1);
  assert.equal(document.body.children.length, 1);
  popout.pressEscape();
  assert.equal(popout.keydown.size, 0);
  assert.equal(document.keydown.size, 1);
});

test("opening another image replaces the current lightbox and unload cleans every window", () => {
  const { render, document, plugin } = harness();
  const popout = makeDocument();
  const main = render("![[a.svg]]\n![[b.svg]]");
  main.children[0].listeners.click();
  main.children[1].listeners.click();
  render("![[c.svg]]", popout).children[0].listeners.click();
  assert.equal(document.body.children.length, 1);
  assert.equal(document.body.children[0].children[0].attributes.src, "app://vault/b.svg");
  plugin.onunload();
  for (const windowDocument of [document, popout]) {
    assert.equal(windowDocument.body.children.length, 0);
    assert.equal(windowDocument.keydown.size, 0);
  }
});

test("closing a pop-out removes its overlay and listener without affecting the main window", () => {
  const { render, document, workspaceEvents } = harness();
  const popout = makeDocument();
  render("![[a.svg]]").children[0].listeners.click();
  render("![[b.svg]]", popout).children[0].listeners.click();
  workspaceEvents["window-close"](null, { document: popout });
  assert.equal(popout.body.children.length, 0);
  assert.equal(popout.keydown.size, 0);
  assert.equal(document.body.children.length, 1);
  assert.equal(document.keydown.size, 1);
});
