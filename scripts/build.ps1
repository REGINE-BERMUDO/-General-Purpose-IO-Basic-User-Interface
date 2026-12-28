# Compile from source without relying on CubeIDE's generated Debug makefiles.
param([string]$ToolchainBin = '')
$ErrorActionPreference = 'Stop'

function Invoke-ArmTool([string]$Name, [string[]]$Arguments) {
    $tool = "arm-none-eabi-$Name"
    if ($ToolchainBin) { $tool = Join-Path $ToolchainBin $tool }
    & $tool @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$tool failed ($LASTEXITCODE)" }
}

Push-Location "$PSScriptRoot/.."
try {
    Invoke-ArmTool gcc @('-dumpfullversion')
    New-Item -ItemType Directory -Force build | Out-Null
    $cpu = @('-mcpu=cortex-m4', '-mthumb', '-mfpu=fpv4-sp-d16', '-mfloat-abi=hard')
    $flags = $cpu + @(
        '-DSTM32F407xx', '-DUSE_HAL_DRIVER', '-DDEBUG', '-std=gnu11',
        '-O0', '-g3', '-Wall', '-Werror=implicit-function-declaration',
        '-ffunction-sections', '-fdata-sections',
        '--specs=nano.specs', '-ICore/Inc', '-IDrivers/STM32F4xx_HAL_Driver/Inc',
        '-IDrivers/STM32F4xx_HAL_Driver/Inc/Legacy', '-IDrivers/CMSIS/Include',
        '-IDrivers/CMSIS/Device/ST/STM32F4xx/Include'
    )
    $objects = @('build/startup.o')
    Invoke-ArmTool gcc ($cpu + @('-c', 'Core/Startup/startup_stm32f407zgtx.s', '-o', $objects[0]))
    $sources = Get-ChildItem Core/Src, Drivers/STM32F4xx_HAL_Driver/Src -Filter *.c -File
    foreach ($source in $sources) {
        $object = "build/$($source.BaseName).o"
        if ($object -in $objects) { throw "Duplicate object name $object" }
        Invoke-ArmTool gcc ($flags + @('-c', $source.FullName, '-o', $object))
        $objects += $object
    }
    Invoke-ArmTool gcc ($cpu + $objects + @(
        '-TSTM32F407ZGTX_FLASH.ld', '--specs=nosys.specs', '--specs=nano.specs',
        '-static', '-Wl,--gc-sections', '-Wl,-Map=build/LAB_6.map',
        '-Wl,--start-group', '-lc', '-lm', '-Wl,--end-group', '-o', 'build/LAB_6.elf'
    ))
    Invoke-ArmTool size @('build/LAB_6.elf')
} finally {
    Pop-Location
}
