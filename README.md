# CTTBench

CTTBench is a benchmarking framework and CLI tool intended to evaluate the performance of *constant-time verification tools* (CT-tools). We created it to compare **SCOUT-CT** with others CT tools. Currently, CTTBench implements the possibility to test [Microwalk](https://github.com/microwalk-project/Microwalk), [Binsec](https://github.com/binsec/binsec) and SCOUT-CT. 

In this repository, SCOUT-CT is also referred to as "ya-cttool"

CTTBench was disigned with reproducibility and extensibility in mind. Too much scientific papers about new constant-time verification techniques provide an implementation for a new CT-tool
and a comparison with existing tools. However, non of them provide the complete code used for testing. It is therefore impossible to replicate the experiments to understand how the results presented were achieved. This contradicts the principle that all experiments must be reproducible in order to be considered scientific.

CTTbench is an attempt to solve this problem. It attempts to provide a standardized approach to testing CT-tools. The fundamental idea is that an experiment must be reproducible simply by executing a series of commands in a terminal. To ensure the reproducibility of test case compilation environments and CT-tool execution environments, CTTBench relies on Docker.

CTTBench is a proof of concept. We manually verified that the results correspond to our expectations for the tools we compared.

Bugs and errors may exist. However, thanks to this repository, anyone can verify how we obtained our results in detail.

## Targets

In the CTTBench framework, a target is a piece of code that can be compiled into a binary file for analysis by a CT-tool.

### Targeted libraries

The directory `bench-libs` contains the libraries from whose functions are used as targets for the framework :

- `ctexamples` contains simple examples. Their purpose is to showcase the detection capabilities of CT-tools on canonical examples. This library is directly included in CTTBench.
- `tiny-AES-c` is library whose purpose is to offer a lightweith AES implementation for embeded systems. [`tiny-AES-c`](https://github.com/kokke/tiny-AES-c) uses lookup tables for the `sbox` operations and is not protected against side channel attacks. The AES encryption function is expected to be easy for CT tools to analyze and should demonstrate the ability to detect vulnerabilities to cash-based timing attacks.
- [`LibHydrogen`](https://github.com/jedisct1/libhydrogen) is a lightweith implementation of `libsodium`. It implements useful cryptographic algorithms for current cryptographic operations, such as digital signatures, symmetric and asymmetric encryption, and symmetric data authentication. `LibHydrogen` is written with constant-time programming in mind. We included this library to demonstrate CT-Tools' ability to analyze lightweight yet complex cryptographic functions through its public API, as well as its ability to prove that a program is secure. We do not expect to discover unkown vulnerabilities in `LibHydrogen`.
- [`BearSSL`](https://bearssl.org/) is a feature-rich, highly portable, extensible and secured TLS library. `BearSSL` is written with constant-time programming in mind. We chose this library for the same purpose as `LibHydrogen` and more specifically to include a constant-time implementation of AES in CTTBench.

### Writing targets for tools

Each tool has its own method of testing functions from external libraries. In this framework, we create a separate directory for each CT tool. This directory contains a `targets` subdirectory with the source code for the targets. To compare the CT-tools, one target may correspond to testing one cryptographic function imported from one of the above-listed libraries. The framework then requires a script that builds all targets at once in the `build` directory of the CT-tool.

## Instlling CTTBench

### Prerequisites
- CTTBench requires Python 3.12.
- CTTBench is built with [PDM](https://pdm-project.org/en/latest/). To use CTTBench, install PDM.
- CTTBench relies heavily on [Docker](docker.io). Each step necessary to generate the final results is run in a container. To use CTTBench, first [install Docker](https://docs.docker.com/get-started/get-docker/) on your machine.

Note that CTTBench itself runs on the host machine.

### Install

- Run the command `pdm install` from the root directory of the repository. This will create a Python virtual environement and install all the required Python packages.
- Run `source .venv/bin/activate` to activate the Python environement.
- Run `cttbench --help` to see if CTTBench is correctly installed. This should print the help message of `cttbench`.
- External libraries are imported as git submodules. To fetch the submodules, run:
    1. `git submodule init`
    2. `git submodule update`

## Using CTTBench

### Configuration files

CTTBench contains several configuration files. They are located in the following directories :

- `config/*`: These configurations are used by CTTBench to know how to run a command. 
  - `common.yaml` : configuration loaded every time the `cttbench` is run.
  - `latex.yaml` : configuration specific to the `build-latex` command.
  - The other configurations correspond to the CT-tools included in CTTBench.
- `<tool-folder>/config/*`: Theses configurations are used by the corresponding CT-tool to run the targets inside its Docker container. They are specific to the CT-tool, not to CTTBench.

### Subcommands

Before running a subcommand, you need to export the shell variable `APP_UID` with the id of your user. This is necessary to setup the correct permissions in the Docker images.

> Example : `export APP_UID=1001`

Each subcommand correspond to a step of running `cttbench`. These steps must be run in the order listed below. You do not need to run the preceding steps if you want to rerun a specific step.


To run a step, one or more configuration file must be provided with the `-c` option.

> Examples :
> - `cttbench -c config/mw.yaml build` : run the build step for the tool defined in `config/mw.yaml`
> - `cttbench -c config/mw.yaml -c config/ya-cttool.yaml build`: run the successively the build step for the tool defined in each configuration file.

The steps are listed bellow:
1. **build** : these step use the Docker image defined in `docker/Dockerfile.build` to build the targets.
2. **setup** : setup step. Not needed by all CT-tools. Run 
3. **run** : run the analysis. The data output of the CT-tool is saved under the `results` directory.
  The targets to analyse have to be defined in the `config/common.yaml` file.
4. **export** : export the data saved in a `run_*` subdirectory by formatting it in a standard way.
5. **build-latex** : build a PDF from the latex talbes output of the `export` command.

The Docker image is automatically built if needed for the steps `build`, `setup`, and `run`.

**REMARK :** the docker images used by Binsec and SCOUT-CT are not public.
- For Binsec, you may build the Docker base image by using the `Dockerfile.base` file.
- For SCOUT-CT, the base Dockerfile is located in the `ya-cttool/atlas-proto1` Github repository.

## Full example

```
cttbench -c config/binsec.yaml -c config/mw.yaml -c config/ya-cttool.yaml build
cttbench -c config/binsec.yaml -c config/mw.yaml -c config/ya-cttool.yaml setup
cttbench -c config/binsec.yaml -c config/mw.yaml -c config/ya-cttool.yaml run
cttbench -c config/binsec.yaml -c config/mw.yaml -c config/ya-cttool.yaml export -p results/run_0
cttbench -c config/latex.yaml build-latex -p results/run_0_export
```

## Extends CTTBench

TODO
