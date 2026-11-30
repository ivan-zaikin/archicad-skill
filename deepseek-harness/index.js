import { readFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from 'yaml';

export const name = 'archicad-skill';
export const inject = ['skills'];

export function apply(ctx) {
  const path = fileURLToPath(new URL('../skills/archicad/SKILL.md', import.meta.url));
  const markdown = readFileSync(path, 'utf8');
  const skill = /^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/.exec(markdown);
  if (!skill) {
    throw new Error('Archicad SKILL.md is missing its YAML frontmatter');
  }

  const [, frontmatter, content] = skill;
  const { name, description } = parse(frontmatter) ?? {};
  if (name !== 'archicad' || typeof description !== 'string' || !description.trim()) {
    throw new Error('Archicad SKILL.md must define its name and description');
  }

  ctx.skills.register({
    name,
    description: description.trim(),
    content: content.trim(),
    source: 'runtime',
    path,
    resourceBase: { kind: 'directory', path: dirname(path) },
  });
}
