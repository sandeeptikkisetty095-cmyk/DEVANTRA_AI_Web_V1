
"use strict";

var view=document.getElementById('view');
document.getElementById('yr').textContent=new Date().getFullYear();

/* DOM helper */

function el(tag,attrs,kids){
  var n=document.createElement(tag);

  if(attrs){
    Object.keys(attrs).forEach(function(k){
      if(k==='class'){
        n.className=attrs[k];
      }else if(k==='text'){
        n.textContent=attrs[k];
      }else{
        n.setAttribute(k,attrs[k]);
      }
    });
  }

  (kids||[]).forEach(function(c){
    if(c){
      n.appendChild(typeof c==='string'?document.createTextNode(c):c);
    }
  });

  return n;
}

var ARROW='<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 8h12M9 3l5 5-5 5"/></svg>';

function arrow(){
  var s=document.createElement('span');
  s.innerHTML=ARROW;
  return s.firstChild;
}

/* Navigation */

function go(url){
  history.pushState(null,'',url);
  route();
  window.scrollTo(0,0);
}

document.addEventListener('click',function(e){
  var a=e.target.closest('a[data-nav]');
  if(!a||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
  e.preventDefault();
  go(a.getAttribute('href'));
});

window.addEventListener('popstate',route);

/* API */

function api(path){
  return fetch(path).then(function(r){
    if(!r.ok){
      var e=new Error('HTTP '+r.status);
      e.status=r.status;
      throw e;
    }
    return r.json();
  });
}

/* Shared helpers */

function crumbs(items){
  var c=el('div',{class:'crumbs'});

  items.forEach(function(it,i){
    if(i)c.appendChild(el('span',{class:'sep',text:'/'}));

    c.appendChild(
      it.href
        ?el('a',{href:it.href,'data-nav':'1',text:it.text})
        :el('span',{text:it.text})
    );
  });

  return c;
}

function show(nodes){
  view.textContent='';
  nodes.forEach(function(n){view.appendChild(n)});
}

function fail(msg){
  show([
    el('p',{class:'state',text:msg||'Something went wrong. Please try again.'}),
    el('p',{class:'state'},[
      el('a',{class:'btn ghost',href:'/library','data-nav':'1',text:'Back to the library'})
    ])
  ]);
}

function setTitle(t){
  document.title=t+' | DEVANTRA AI';
}

/* Subject library */

function libraryView(){

  setTitle('Subject Library');

  show([el('p',{class:'state',text:'Loading subjects...'})]);

  api('/api/library/subjects').then(function(d){

    var all=d.subjects.filter(function(s){
      return s.status==='available'&&s.verified>0;
    });

    var q='';

    var head=el('div',null,[
      el('span',{class:'kicker',text:'Complete subject knowledge'}),
      el('h1',{text:'Explore the foundations.'}),
      el('p',{
        class:'sub',
        text:'Explore completed ECE subjects with verified explanations and textbook references.'
      })
    ]);

    var input=el('input',{
      type:'search',
      placeholder:'Search subjects...',
      'aria-label':'Search subjects'
    });

    var search=el('label',{class:'search'});

    search.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="11" cy="11" r="6"/><path d="m20 20-4.5-4.5"/></svg>';
    search.appendChild(input);

    var chips=el('div',{class:'chips'},[
      el('span',{class:'chip on',text:'Completed subjects'})
    ]);

    var tools=el('div',{class:'tools'},[search,chips]);
    var count=el('p',{class:'count'});
    var grid=el('div',{class:'grid'});

    function draw(){

      var list=all.filter(function(s){
        return !q||s.name.toLowerCase().indexOf(q)>-1;
      });

      count.textContent=list.length+' subject'+(list.length===1?'':'s')+' shown';
      grid.textContent='';

      if(!list.length){
        grid.appendChild(el('p',{
          class:'state',
          text:'No completed subjects match your search.'
        }));
        return;
      }

      list.forEach(function(s){

        var card=el('a',{
          class:'scard tilt',
          href:'/library?subject='+encodeURIComponent(s.name),
          'data-nav':'1'
        },[
          el('span',{class:'tag live',text:'Available'}),
          el('h3',{text:s.name}),
          el('p',{text:s.verified+' verified records'})
        ]);

        grid.appendChild(card);
      });

      enableTilt();
    }

    input.addEventListener('input',function(){
      q=input.value.trim().toLowerCase();
      draw();
    });

    show([head,tools,count,grid]);
    draw();

  }).catch(function(){
    fail('Could not load the subjects.');
  });
}

/* One subject */

function subjectView(name){

  setTitle(name);
  show([el('p',{class:'state',text:'Loading topics...'})]);

  api('/api/library/subjects/'+encodeURIComponent(name)+'/topics').then(function(d){

    var nodes=[
      crumbs([{text:'Library',href:'/library'},{text:name}]),
      el('span',{class:'kicker',text:d.branch+' subject'}),
      el('h1',{text:name}),
      el('p',{
        class:'sub',
        text:d.count
          ?d.count+' verified records in '+d.topics.length+' topic areas. Open any topic to read the explanation with its textbook reference.'
          :'Verified content for this subject is on its way.'
      })
    ];

    if(!d.count){

      nodes.push(el('div',{class:'empty',style:'margin-top:30px'},[
        el('h3',{text:'Content being added'}),
        el('p',{
          text:'Detailed units, chapters, examples and references have not been curated for this subject yet.'
        }),
        el('a',{
          class:'btn primary',
          href:'/chat?q='+encodeURIComponent('Explain the basics of '+name),
          text:'Ask the assistant instead'
        })
      ]));

    }else{

      var wrap=el('div',{style:'margin-top:34px'});

      d.topics.forEach(function(g){

        var box=el('section',{class:'tgroup'},[
          el('h2',{text:g.topic})
        ]);

        g.items.forEach(function(it){

          var row=el('a',{
            class:'trow',
            href:'/library?topic='+it.id,
            'data-nav':'1'
          },[
            el('div',null,[
              el('b',{text:it.title}),
              it.source_page?el('small',{text:it.source_page}):null
            ]),
            arrow()
          ]);

          box.appendChild(row);
        });

        wrap.appendChild(box);
      });

      nodes.push(wrap);
    }

    show(nodes);

  }).catch(function(e){
    fail(e.status===404?'That subject was not found.':'Could not load this subject.');
  });
}

/* Topic explanation */

function bodyNodes(text){

  var out=[];

  (text||'').split(/\n\s*\n/).forEach(function(block,i){

    block=block.trim();
    if(!block)return;

    var isList=/^\s*(\d+[\.\)]|[-*])\s/m.test(block);

    out.push(el('p',{
      class:(i===0?'lead':'')+(isList?' list':''),
      text:block
    }));
  });

  return out;
}

/* Video learning */

function createVideoPanel(t){

  var collections={

    "Digital Electronics":{
      description:"Supplementary Digital Electronics lectures from Neso Academy.",
      playlists:[
        {
          title:"Neso Academy — Digital Electronics",
          id:"PLBlnK6fEyqRjMH3mWf6kwqiTbT798eAOm"
        }
      ],
      links:[]
    },

    "Microprocessors":{
      description:"Learn the 8085 and 8086 microprocessors, including architecture, instruction sets and assembly-language programming.",
      playlists:[
        {
          title:"Neso Academy — 8085 Microprocessor",
          id:"PLBlnK6fEyqRjMH3mWf6kwqiTbT798eAOm"
        }
      ],
      links:[
        {
          title:"8086 Architecture and Programming Lessons",
          url:"https://www.youtube.com/results?search_query=8086+microprocessor+architecture+registers+memory+segmentation+instruction+set+assembly+language"
        }
      ]
    },

    "Microcontrollers":{
      description:"Study the 8051 microcontroller through topic-wise video lessons.",
      playlists:[],
      links:[
        {
          title:"8051 Architecture and Basics",
          url:"https://www.youtube.com/results?search_query=8051+microcontroller+architecture+basics+Neso+Academy"
        },
        {
          title:"8051 Instruction Set and Addressing Modes",
          url:"https://www.youtube.com/results?search_query=8051+instruction+set+addressing+modes"
        },
        {
          title:"8051 Timers and Counters",
          url:"https://www.youtube.com/results?search_query=8051+timers+counters+programming"
        },
        {
          title:"8051 Serial Communication and UART",
          url:"https://www.youtube.com/results?search_query=8051+serial+communication+UART"
        },
        {
          title:"8051 Interrupts",
          url:"https://www.youtube.com/results?search_query=8051+interrupts+explained"
        }
      ]
    },

    "VLSI Design":{
      description:"Explore VLSI fundamentals, MOSFET operation, CMOS circuits, fabrication and physical design.",
      playlists:[],
      links:[
        {
          title:"VLSI Design — Complete Video Lessons",
          url:"https://www.youtube.com/results?search_query=VLSI+design+complete+course+lectures"
        },
        {
          title:"MOSFET Fundamentals",
          url:"https://www.youtube.com/results?search_query=MOSFET+working+principle+VLSI"
        },
        {
          title:"CMOS Inverter and Logic Gates",
          url:"https://www.youtube.com/results?search_query=CMOS+inverter+CMOS+logic+gates+VLSI"
        },
        {
          title:"CMOS Fabrication Process",
          url:"https://www.youtube.com/results?search_query=CMOS+fabrication+process+VLSI"
        },
        {
          title:"VLSI Physical Design",
          url:"https://www.youtube.com/results?search_query=VLSI+physical+design+floorplanning+placement+routing"
        },
        {
          title:"NPTEL — VLSI Design",
          url:"https://nptel.ac.in/courses/117101058"
        },
        {
          title:"NPTEL — VLSI Physical Design",
          url:"https://nptel.ac.in/courses/106105161"
        }
      ]
    }

  };

  var collection=collections[t.subject];

  if(!collection){
    return null;
  }

  var panel=el('section',{
    class:'video-learning',
    id:'video-learning'
  });

  panel.appendChild(el('h2',{text:'Video Learning'}));

  panel.appendChild(el('p',{
    class:'video-description',
    text:collection.description
  }));

  /* Embedded playlists */

  (collection.playlists||[]).forEach(function(playlist){

    var section=el('div',{class:'video-section'},[
      el('h3',{text:playlist.title})
    ]);

    var frame=el('iframe',{
      src:'https://www.youtube-nocookie.com/embed/videoseries?list='+playlist.id,
      title:playlist.title,
      loading:'lazy',
      allow:'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share',
      allowfullscreen:''
    });

    section.appendChild(el('div',{class:'video-frame'},[frame]));

    section.appendChild(el('a',{
      class:'video-link',
      href:'https://www.youtube.com/playlist?list='+playlist.id,
      target:'_blank',
      rel:'noopener noreferrer',
      text:'Open complete playlist on YouTube →'
    }));

    panel.appendChild(section);

  });

  /* Topic-wise external lessons */

  (collection.links||[]).forEach(function(link){

    var section=el('div',{class:'video-section'},[
      el('h3',{text:link.title}),
      el('div',{class:'video-actions'},[
        el('a',{
          class:'btn ghost',
          href:link.url,
          target:'_blank',
          rel:'noopener noreferrer',
          text:link.url.indexOf('nptel.ac.in')!==-1
            ?'Open NPTEL course'
            :'Find lessons on YouTube'
        })
      ])
    ]);

    panel.appendChild(section);

  });

  return panel;
}

/* One topic */

function topicView(id){

  show([el('p',{class:'state',text:'Loading...'})]);

  api('/api/library/topics/'+encodeURIComponent(id)).then(function(t){

    setTitle(t.title);

    var main=el('div',null,[
      el('span',{
        class:'kicker',
        text:t.topic+(t.subtopic?' / '+t.subtopic:'')
      }),
      el('h1',{text:t.title})
    ]);

    var body=el('div',{class:'body'},bodyNodes(t.content));
    main.appendChild(body);

    if(t.source_title||t.source_page){

      main.appendChild(el('div',{class:'srcbox'},[
        el('b',{text:'Source: '}),
        t.source_title||'',
        t.source_page?' ('+t.source_page+')':'',
        el('div',{
          class:'note',
          text:'This explanation is written in our own words and checked against the book. Always confirm important details in the printed text.'
        })
      ]));
    }

    var videoPanel=createVideoPanel(t);

    if(videoPanel){
      main.appendChild(videoPanel);
    }

    var ask=el('a',{
      class:'btn primary',
      href:'/chat?q='+encodeURIComponent('Explain '+t.title),
      text:'Ask the assistant'
    });

    var teacher=el('a',{
      class:'btn ghost',
      'aria-disabled':'true',
      href:'#',
      text:'Ask an experienced teacher'
    });

    var video;

    if(videoPanel){

      video=el('a',{
        class:'btn ghost',
        href:'#video-learning',
        text:'Watch videos'
      });

      video.addEventListener('click',function(e){
        e.preventDefault();
        videoPanel.scrollIntoView({behavior:'smooth',block:'start'});
      });

    }else{

      video=el('a',{
        class:'btn ghost',
        'aria-disabled':'true',
        href:'#',
        text:'Videos coming soon'
      });

    }

    var side=el('aside',{class:'side'},[
      el('div',{class:'box'},[
        el('h4',{text:'Go further'}),
        ask,
        teacher,
        video
      ])
    ]);

    if(t.related&&t.related.length){

      var rel=el('div',{class:'box rel'},[
        el('h4',{text:'More in this topic'})
      ]);

      t.related.slice(0,8).forEach(function(r){

        rel.appendChild(el('a',{
          href:'/library?topic='+r.id,
          'data-nav':'1',
          text:r.title
        }));

      });

      side.appendChild(rel);
    }

    show([
      crumbs([
        {text:'Library',href:'/library'},
        {text:t.subject,href:'/library?subject='+encodeURIComponent(t.subject)},
        {text:t.title}
      ]),
      el('div',{class:'article'},[main,side])
    ]);

  }).catch(function(e){

    fail(
      e.status===404
        ?'That topic was not found, or it is not verified yet.'
        :'Could not load this topic.'
    );

  });
}

/* Router */

function route(){

  var p=new URLSearchParams(location.search);

  if(p.get('topic')){
    topicView(p.get('topic'));
  }else if(p.get('subject')){
    subjectView(p.get('subject'));
  }else{
    libraryView();
  }
}

/* Small 3D tilt */

function enableTilt(){

  if(
    !matchMedia('(hover:hover) and (pointer:fine)').matches||
    matchMedia('(prefers-reduced-motion:reduce)').matches
  ){
    return;
  }

  document.querySelectorAll('.tilt').forEach(function(c){

    if(c._t)return;
    c._t=1;

    c.addEventListener('pointermove',function(e){

      var r=c.getBoundingClientRect();
      var x=(e.clientX-r.left)/r.width-.5;
      var y=(e.clientY-r.top)/r.height-.5;

      c.style.transform=
        'rotateX('+(-y*8)+'deg) rotateY('+(x*10)+'deg) translateZ(5px)';

    });

    c.addEventListener('pointerleave',function(){
      c.style.transform='';
    });

  });
}

/* Start application */

route();

