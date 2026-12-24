execute in minecraft:the_end positioned 100 80 100 run summon minecraft:armor_stand ~ ~ ~ {Tags:["pwt"],NoGravity:1b}
execute in minecraft:the_nether run setblock 100 80 100 minecraft:stone
execute in minecraft:the_nether run fill 100 80 100 100 80 100 minecraft:air destroy
execute in minecraft:the_end run kill @e[type=minecraft:armor_stand,tag=pwt]
scoreboard players add #cross pwt 1
schedule function pwttest:cross 20t
