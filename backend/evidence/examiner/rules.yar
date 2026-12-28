// Rules in the YARA format, which malware analysts share with each other.
// "technique" is the number in MITRE ATT&CK, the public list of what attackers do.
// A team can add its own rules here. A match is a hint for a person, never a proof.

rule Hidden_Tor_Address
{
    meta:
        meaning = "Address of a hidden site in the Tor network"
        technique = "T1090.003"
    strings:
        $address = /[a-z2-7]{56}\.onion/ nocase ascii wide
    condition:
        $address
}

rule PHP_Web_Shell
{
    meta:
        meaning = "Web page that runs commands sent by a visitor"
        technique = "T1505.003"
    strings:
        $php = "<?php" nocase
        $run = /(system|shell_exec|passthru)\s*\(\s*\$_(GET|POST|REQUEST)/ nocase
    condition:
        $php and $run
}

rule EICAR_Test_File
{
    meta:
        meaning = "The harmless file that tests virus scanners"
        technique = ""
    strings:
        $name = "EICAR-STANDARD-ANTIVIRUS-TEST-FILE"
    condition:
        $name
}
