# Snakemake Wrapper for esm_master

Snakemake wrapper for `esm_master` - the installation manager for Earth System Model (ESM) components. This wrapper enables automated model installation workflows within Snakemake pipelines.

## Overview

`esm_master` is the installation component of [esm-tools](https://github.com/esm-tools/esm_tools) that handles downloading, configuring, and compiling Earth System Models. This wrapper integrates esm_master commands into Snakemake workflows for reproducible model management.

### Supported Operations

| Subcommand | Purpose | Typical Use |
|------------|---------|-------------|
| **get** | Download source code | Fetch model from repository |
| **conf** | Configure model | Generate build configuration |
| **comp** | Compile binaries | Build model executables |
| **clean** | Clean build files | Remove build artifacts |
| **install** | Complete setup | get + conf + comp (default) |
| **recomp** | Rebuild | conf + comp (after changes) |

All commands follow the pattern: `esm_master <subcommand>-<model>-<version>`

## Installation

### Requirements

- esm-tools v6.59.2 or compatible
- Python >= 3.10
- Snakemake >= 7.0
- Configured esm-tools environment

### Setup

The wrapper is available from the repository:

```bash
git clone https://github.com/esm-tools/snakemake-wrapper.git
```

## Usage

### Basic Usage

```python
rule install_model:
    output: touch("models/{model}-{version}/.installed")
    params:
        model="{model}",
        version="{version}",
        subcommand="install"  # default, can be omitted
    log: "logs/{model}-{version}-install.log"
    wrapper:
        "https://github.com/esm-tools/snakemake-wrapper/raw/v6.59.2-1.0.0/esm_master"
```

### Individual Steps

```python
rule download_model:
    output: touch("models/{model}-{version}/.downloaded")
    params:
        model="fesom",
        version="2.0",
        subcommand="get"
    log: "logs/fesom-2.0-get.log"
    wrapper:
        "https://github.com/esm-tools/snakemake-wrapper/raw/v6.59.2-1.0.0/esm_master"

rule configure_model:
    input: "models/{model}-{version}/.downloaded"
    output: touch("models/{model}-{version}/.configured")
    params:
        model="{model}",
        version="{version}",
        subcommand="conf"
    log: "logs/{model}-{version}-conf.log"
    wrapper:
        "https://github.com/esm-tools/snakemake-wrapper/raw/v6.59.2-1.0.0/esm_master"

rule compile_model:
    input: "models/{model}-{version}/.configured"
    output: touch("models/{model}-{version}/.compiled")
    params:
        model="{model}",
        version="{version}",
        subcommand="comp"
    log: "logs/{model}-{version}-comp.log"
    wrapper:
        "https://github.com/esm-tools/snakemake-wrapper/raw/v6.59.2-1.0.0/esm_master"
```

### Multiple Models

```python
MODELS = {
    "fesom": "2.0",
    "echam": "6.3",
    "awicm": "3.0"
}

rule all:
    input:
        expand("models/{model}-{version}/.installed",
               zip,
               model=MODELS.keys(),
               version=MODELS.values())

rule install_any_model:
    output: touch("models/{model}-{version}/.installed")
    params:
        model="{model}",
        version="{version}"
    log: "logs/{model}-{version}-install.log"
    wrapper:
        "https://github.com/esm-tools/snakemake-wrapper/raw/v6.59.2-1.0.0/esm_master"
```

### With Extra Arguments

```python
rule install_with_options:
    output: touch("models/{model}-{version}/.installed")
    params:
        model="awicm",
        version="3.0",
        extra="--verbose --check"
    log: "logs/awicm-3.0-install.log"
    wrapper:
        "https://github.com/esm-tools/snakemake-wrapper/raw/v6.59.2-1.0.0/esm_master"
```

### Local Development

For local testing or development:

```python
rule install_local:
    output: touch("models/{model}-{version}/.installed")
    params:
        model="{model}",
        version="{version}"
    wrapper:
        "file:///path/to/snakemake_wrapper/esm_master"
```

## Parameters

### Required Parameters

- **model** (str): Model name
  - Examples: `"fesom"`, `"echam"`, `"awicm"`, `"oifs"`
  - Must match available esm-tools model configurations

- **version** (str): Model version
  - Examples: `"2.0"`, `"6.3"`, `"3.0"`
  - Must match available model version in esm-tools

### Optional Parameters

- **subcommand** (str, default: `"install"`): Operation to perform
  - Options: `"get"`, `"conf"`, `"comp"`, `"clean"`, `"install"`, `"recomp"`

- **extra** (str, default: `""`): Additional command-line flags
  - Passed directly to esm_master
  - Example: `"--verbose --check"`

## Output Files

esm_master operates on the esm-tools directory structure. Typical locations:

```
~/.esmtoolsrc                    # Configuration file
~/esm_tools/                     # Default base directory
  ├── models/
  │   ├── fesom-2.0/
  │   │   ├── src/              # Source code (after get)
  │   │   ├── build/            # Build files (after conf)
  │   │   └── bin/              # Binaries (after comp)
  │   └── awicm-3.0/
  │       └── ...
  └── ...
```

## Common Models

Popular Earth System Models supported by esm-tools:

- **AWICM** (AWI Climate Model): Coupled atmosphere-ocean-sea ice
- **FESOM** (Finite Element Sea ice-Ocean Model): Unstructured mesh ocean
- **ECHAM**: Atmospheric general circulation model
- **OIFS**: OpenIFS atmospheric model
- **NEMO**: Ocean modeling framework
- **PISM**: Parallel Ice Sheet Model

For complete list, see [esm-tools documentation](https://esm-tools.readthedocs.io).

## Workflow Integration

### With esm_runscripts Wrapper

Combine model installation and execution:

```python
# Install model first
rule install:
    output: touch("models/{model}-{version}/.installed")
    params:
        model="{model}",
        version="{version}"
    wrapper:
        "https://github.com/esm-tools/snakemake-wrapper/raw/v6.59.2-1.0.0/esm_master"

# Then run simulations
from esm_runscripts_wrapper import get_resources

rule run_simulation:
    input: "models/{model}-{version}/.installed"
    output: touch("results/{expid}_complete.done")
    params:
        runscript="{model}.yaml",
        task="compute",
        expid="{expid}"
    resources:
        **get_resources("{model}.yaml", "compute", expid="{expid}")
    wrapper:
        "https://github.com/esm-tools/snakemake-wrapper/raw/v6.59.2-1.0.0/esm_runscripts"
```

## Troubleshooting

### Model Not Found

**Symptom**: `esm_master: model not found`

**Solutions**:
- Verify model name matches esm-tools configuration
- Check available models: `esm_master --list-models`
- Ensure esm-tools is properly installed: `pip show esm-tools`

### Version Not Available

**Symptom**: `version X.Y not available for model`

**Solutions**:
- Check available versions in esm-tools configs
- Look in `~/.esmtools/` or esm-tools install location
- Verify version string format matches configuration

### Compilation Fails

**Symptom**: `comp` subcommand fails

**Solutions**:
- Check compiler availability: `which gfortran`, `which gcc`
- Verify required libraries (NetCDF, MPI, etc.)
- Review log file specified in `log:` directive
- Ensure compute environment matches esm-tools config

### Permission Errors

**Symptom**: Cannot write to installation directory

**Solutions**:
- Check permissions on esm-tools directory
- Configure custom installation path in `~/.esmtoolsrc`
- Ensure sufficient disk space

## Configuration

esm-tools uses `~/.esmtoolsrc` for configuration. Example:

```yaml
# Custom installation directory
base_dir: /work/models/esm_tools

# Compute environment
computer_name: albedo

# Module system
use_modules: true
```

See [esm-tools documentation](https://esm-tools.readthedocs.io) for details.

## Version Compatibility

This wrapper uses compound versioning: `v<esm-tools-version>-<wrapper-version>`

- **v6.59.2-1.0.0**: esm-tools v6.59.2, wrapper v1.0.0

The wrapper version indicates changes to the wrapper logic itself, while the esm-tools version indicates compatibility.

## Testing

Run the test suite:

```bash
cd esm_master/test
snakemake --cores 1 --use-conda
```

## Related Tools

- [esm_runscripts wrapper](../esm_runscripts/): For model execution
- [esm-tools](https://github.com/esm-tools/esm_tools): Core ESM workflow tools
- [esm-tools documentation](https://esm-tools.readthedocs.io): Complete reference

## Contributing

Contributions welcome! Please:
1. Test with your ESM setup
2. Report issues with model/version combinations
3. Suggest improvements for common workflows
4. Share usage patterns

## License

MIT License - see [LICENSE](../LICENSE) for details.

## Authors

- **Paul Gierz** - paul.gierz@awi.de

## Citation

If you use this wrapper in your research, please cite:

```bibtex
@software{snakemake_esm_master,
  title = {Snakemake Wrapper for esm\_master},
  author = {Gierz, Paul},
  year = {2025},
  url = {https://github.com/esm-tools/snakemake-wrapper}
}
```

Also consider citing esm-tools:

```bibtex
@software{esm_tools,
  title = {ESM-Tools: Easy Scripting for Earth System Models},
  author = {Gierz, Paul and Barbi, Dirk and others},
  year = {2024},
  url = {https://github.com/esm-tools/esm_tools}
}
```
