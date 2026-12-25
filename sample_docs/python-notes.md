# Python notes

A sample note, invented for this demo.

## Virtual environments
One environment per project. Never install project packages into the system Python, because two
projects will sooner or later need different versions of the same package.

## Reading files safely
Always pass `encoding="utf-8"` to `open`. On Windows the default can be an older code page, and
accented letters come out wrong or raise an error.

## When to use a dataclass
Use one when a function returns three or more values that belong together. For two values a tuple is fine.
