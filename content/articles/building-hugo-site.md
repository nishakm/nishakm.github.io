+++
date = '2024-11-25T06:12:58-08:00'
draft = false
title = 'Moving to Hugo'
subtitle = 'A sysadmin type tries web development, with a bit of existentialism thrown in'
tags = ['code', 'web']
+++

After getting back into long-form writing, I realized that I could no longer get my Jekyll based blog running locally.

It had been a few years, granted, but I had also replaced my hard drive on my personal laptop and had wiped the drive after upgrading to Ubuntu 24.04. I'm not going to write about that right now. Those of us who have thrown our lot into using Linux on a desktop are still waiting on the year of the Linux desktop, which is to say, we live in constant fear of an upgrade preventing us from getting on the internet, or using our audio devices, or losing all of our data. It's fine. I'm fine. The point is that I could no longer run Jekyll locally on my desktop. So I went looking for another blogging framework. I had heard of [Hugo](https://gohugo.io/) from some Go enthusiasts I know. By now, I had overcomed some of the fear I had with programming in Go (spoiler: making a web blog using Hugo does not need Go programming), so I figured it wouldn't hurt to try bringing up a website using Hugo. It couldn't be harder than Jekyll, right? Of course, I was wrong.

The problem with using any framework is that in order to use it, you must first learn it. Learning a framework involves some understanding of the mental state of the folks who created the framework in the first place. It is an exercise in empathy. Unfortunately, in the context of creating a personal website, I have very little empathy to spare. In the case of Hugo, there is a very big empathy wall to overcome. You can tell by looking at Hugo's [documentation](https://gohugo.io/documentation/). It's difficult to tell where to start, what prerequisites are needed in order to get going, and whether you do need to bring in HTML or CSS or, ugh, Node.js. After much flailing about in the documentation, I finally reached out to the good people on Youtube to get myself going. I'll link to the video tutorials I used, but I only followed them until a certain point where I thought I had enough information to go it alone...mostly.

At the time of this writing I used hugo version `v0.140.2-aae02ca612a02e085c08366a9c9279f4abb39d94+extended linux/amd64 BuildDate=2024-12-30T15:01:53Z VendorInfo=snap:0.140.2` (ok ok, I installed it using snap) which creates files that are decidedly different from the files in some of the videos. However, hugo's command line itself had a reasonable way of getting started:

An "empty" theme must be created in order to get the essentials up and running. However, you actually don't need a theme. You just need the files in the generated theme in the correct locations.

```
themes/empty/assets/css/main.css -> assets/css/main.css
themes/empty/layouts/* -> layouts/*
themes/empty/content/posts/_index.md -> content/_index.md
```

At this point I didn't know what everything in "layouts" did, but after some trial and error, I realized I needed everything from it (hence the wildcard - *).

Note that I mostly work in command line. I can't get myself to use an IDE. I don't know why. I'll leave that topic for another time.

Anyway, after moving all the files, I completely deleted the "themes" folder. I ended up with a very basic HTML and CSS type site.

A thing I like about Hugo is that all content is in markdown. Markdown is quite easy to get the hang of for basic formatting, and is perfect for long-form writing. What I don't like about Hugo is that it prefers that you generate all your content from scratch rather than migrating the content from, say an HTML page. In any case, it is reasonably straigtforward to build up skeleton content:

```
$ hugo new content/a_page.md
```

If you are following along, you actually cannot see the content of "a_page" if you run the server again. This is because there is already an `_index.md` in that location that the server is already rendering. In order to make content in certain sections, it has to be in a dedicated folder, which is then referenced in the `hugo.toml` file. I guess this is so that the arrangement of the content is separated from the content. I would think that is something that can be changed in one of the layout files, but I'm actually glad you can change it in one file. Anyway, here's what I added:

```
[[menus.main]]
name = 'Home'
pageRef = '/'
```

At this point, I thought I had enough to start adding content. I also had to modify the `hugo.toml` file as I went along. Here is what I ended up with:

```
baseURL = 'https://example.org/'
languageCode = 'en-us'
title = 'Nisha Kumar'

[taxonomies]                <- what's this???
tags = "topics"

[[menus.main]]
name = 'Home'
pageRef = '/'
weight = 10
 
[[menus.main]]
name = 'Blog'
pageRef = '/blog'
weight = 10

[[menus.main]]
name = 'Articles'
pageRef = '/articles'
weight = 10

[[menus.main]]
name = 'Topics'
pageRef = '/topics'
weight = 10
```

Oh yeah...taxonomies. Hugo has this really nice feature where you can [group](https://gohugo.io/content-management/taxonomies/#default-taxonomies) content types together. Tags is one of the default group. One could disable the defaults and make their own groupings. I don't need that. I just overrode the name "tags" to "topics".

And this is where I would have liked to stop. This layout reminded me of the old internet. The one where there was no ad tracking or cookies. It made me feel very...unburdened? Yeah, that's a good word for now.

A few more things I needed to do. I needed to arrange those links in a straight line, and I needed to center the content. I didn't find much about how to do this. So I decided to look at that "layouts" folder where there was a bunch of weird code. I took a different tact to try and figure out what this was. I used [Claude AI](https://claude.ai).

Reader, I felt really really bad for the folks on YouTube and Stackoverflow, whom I have relied on for years to learn new programming languages and "borrow" code snippets that will do a thing I couldn't figure out how to do myself. This AI was, honestly, really good at explaining what the code in the layouts folder meant and how I can modify it to make the changes I wanted. I thought about how I could ask Claude to give me those unix command line arguments I keep forgetting, or how to parse command line arguments for python (a language I am supposedly fluent with), or what "Random Circuit Sampling" means since I don't know anything about quantum computing.

But alas, I could only go as far as learning there was something called "CSS Flexbox" and I should probably learn to use it somehow. Claude could not understand the whole context of the questions I was asking it, and I was not about to pay $20 a month for that power. So I went on to good ol' W3Schools to learn (or rather re-learn) CSS.

Not that I wasn't using Claude. It almost served as reference material. Yes, I realize I cannot trust it, but I've been operating this way all my life, and I bet you have been too. Think about it: you ask your parents questions, and they answer, and you realize after a bit of trial and error and talking to other people that those answers are sometimes misleading, downright wrong even. As you get more and more sophisticated, you realize the answers you get from your peers, teachers, textbooks, randos on the internet, are not necessarily correct but they do tend towards it, and you understand that nobody and no text can get to the absolute truth because reasons. This is the price of growth and maturity. But I digress. Claude has been very helpful. Still not $20 a month helpful.

Back to CSS. With a combination of Claude generated code, W3School's [CSS Tutorial](https://www.w3schools.com/csS/), and Developer Tools on the Firefox browser, I managed to get the website into a shape I can deal with for now:

[//]: # (TODO: happy website screenshot here)

So what did I learn from all this? For one, I learned that, even today, making a website is hard, and doing any kind of UI is hard. The folks at the coding camps can rest easy knowing that AI is not going to take away the need for actual people demonstrating how to make a nice website. I think Claude is pretty good at explaining code, so if one is really interested in digging under the hood to see what Node.js or React or whatever web frameworks one uses nowadays, Claude is pretty good at explaining what is going on. But beyond that, you'd be hard pressed to get it to read your mind or, at the very least, understand what you are asking it to do for you.

Hugo itself is pretty nice for generating websites from a basic template. I think I will stick with it. I didn't have to code any Go, but I did need to figure out where all the HTML gets hardcoded in so I can insert the styling in the appropriate place. Claude, unfortunately, was not helpful here. I ended up using web development tools on the browser to figure out what the styling actually did.

Oh, and why Claude and not ChatGPT or Gemini? I did try those and I didn't quite like them for code explanation. ChatGPT tends to be rather sychophantic in its responses and it annoys me for some reason (apparently, this is a common complaint). At the time of this writing, Gemini's results are just not accurate enough.

I can either conclude positively by thinking about how awesome technology is, how I learned to use a new tool to make things, and how I should be giving UI designers and developers more credit for the hard work they do, or negatively by worrying about how much I suck at web development and start upskilling here post haste. I choose to end positively here because I understand that there is a lot of consternation about AI taking over coders' jobs. Not to worry, fellow devs! At best, AI for coding works exactly like reading a coding cookbook. It can't replace anyone's vision or imagination. 
