PYTHON = python
UV = uv
INSTALL = $(UV) sync
RUN = $(UV) run
MAIN = src/main.py
SUBDIR = src
CACHE = __pycache__ .mypy_cache \

# ARGS ?= maps/easy/01_linear_path.txt
# ARGS ?= maps/easy/teste.txt
# ARGS ?= maps/easy/02_simple_fork.txt
# ARGS ?= maps/easy/03_basic_capacity.txt
# ARGS ?= maps/medium/01_dead_end_trap.txt
# ARGS ?= maps/medium/02_circular_loop.txt
# ARGS ?= maps/medium/03_priority_puzzle.txt
# ARGS ?= maps/hard/01_maze_nightmare.txt
# ARGS ?= maps/hard/02_capacity_hell.txt
# ARGS ?= maps/hard/03_ultimate_challenge.txt
ARGS ?= maps/challenger/01_the_impossible_dream.txt

all: install

install:
	@echo "🧪 Creating virtual environment..."
	@echo "📦 Installing dependencies (mypy, flake8, pygame)..."
	@$(INSTALL)
	@echo "✅ Setup complete."

run:
	@echo "🚀 Starting Fly-in..."
	@$(RUN) $(MAIN) $(ARGS)

visual:
	@echo "🚀 Starting Fly-in..."
	@$(RUN) $(MAIN) $(ARGS) --visual

debug:
	@echo "🐞 Starting debugger (PDB)..."
	@$(PYTHON) -m pdb $(MAIN) $(ARGS)

lint:
	@echo "🔍 Checking style (flake8)..."
	@$(RUN) flake8 .
	@echo "🧪 Checking types (mypy)..."
	@$(RUN) mypy . --warn-return-any --warn-unused-ignores \
	--ignore-missing-imports --disallow-untyped-defs \
	--check-untyped-defs

lint-strict:
	@echo "🔍 Checking style (flake8)..."
	@$(RUN) flake8 .
	@echo "🛡️ Running MyPy in STRICT mode..."
	@$(RUN) mypy . --strict

clean:
	@echo "🧹 Cleaning Python and MyPy cache..."
	@rm -rf $(CACHE)
	@rm -rf $(addprefix $(SUBDIR)/,$(CACHE))

fclean: clean
	@echo "🗑️ Removing virtual environment..."
	@rm -rf .venv

re: fclean all

.PHONY: all install run debug lint lint-strict clean fclean re visual