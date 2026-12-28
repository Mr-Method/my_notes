---
title: "delete element from ARRAY by value"
---

```perl
# delete element from ARRAY by value
my @array = ('cards', 'privat24', 'easypay', 'ibox', 'portmone', 'help_army', 'credit3');
@array = grep {$_ ne 'message'} @array;
print "@array";
```
